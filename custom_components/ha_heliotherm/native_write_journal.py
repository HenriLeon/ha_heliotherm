"""Runtime journal, explicit provisioning only; never restores write permission."""
from contextlib import contextmanager, closing
from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal
from enum import StrEnum
from hashlib import sha256
import json
import os
from pathlib import Path
import sqlite3
from uuid import uuid4

from .native_write_policy import validate_candidate


class Outcome(StrEnum):
    REJECTED = 'rejected'
    UNCHANGED = 'unchanged'
    CONFIRMED = 'confirmed'
    MISMATCH = 'mismatch'
    UNCERTAIN = 'uncertain'


@dataclass(frozen=True)
class Result:
    outcome: Outcome
    previous: Decimal | None = None
    requested: Decimal | None = None
    observed: Decimal | None = None
    reason: str = ''


class JournalBlocked(RuntimeError):
    pass


COUNTERS = ('confirmed','unchanged','rejected','uncertain','mismatch','reconciled','reserved')
SCHEMA = 1


def endpoint_binding(entry_id, host, port):
    """Logical configuration binding, not verified controller serial identity."""
    if not isinstance(entry_id,str) or not entry_id or not isinstance(host,str) or not host.strip():
        raise ValueError('Invalid configuration identity')
    if type(port) is not int or not 1 <= port <= 65535:
        raise ValueError('Invalid port')
    return sha256(json.dumps([entry_id, host.strip().casefold(), port], separators=(',',':')).encode()).hexdigest()


def unknown_snapshot(health):
    return dict(journal_health=health, reconciliation_required=None, transaction_state=None,
                last_outcome=None, last_parameter=None, last_confirmed_parameter=None,
                last_confirmed_at=None, **dict.fromkeys(COUNTERS))


class RuntimeJournal:
    def __init__(self, path, binding):
        self.path = Path(path).absolute()
        if not isinstance(binding,str) or len(binding) != 64 or any(c not in '0123456789abcdef' for c in binding):
            raise ValueError('Invalid binding')
        self.binding = binding

    @classmethod
    def initialize(cls, path, binding):
        """Explicit first-time provisioning for tests/future setup; no HA caller."""
        journal = cls(path, binding)
        fd = os.open(journal.path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        os.close(fd)
        with journal._transaction() as db:
            db.execute('CREATE TABLE metadata (version INTEGER NOT NULL, binding TEXT NOT NULL)')
            db.execute('INSERT INTO metadata VALUES (?,?)', (SCHEMA,binding))
            db.execute('CREATE TABLE state (singleton INTEGER PRIMARY KEY CHECK(singleton=1), token TEXT, number INTEGER, requested TEXT, status TEXT NOT NULL)')
            db.execute("INSERT INTO state VALUES (1,NULL,NULL,NULL,'clear')")
            db.execute('CREATE TABLE audit (sequence INTEGER PRIMARY KEY AUTOINCREMENT, token TEXT NOT NULL, number INTEGER NOT NULL, requested TEXT NOT NULL, previous TEXT, observed TEXT, event TEXT NOT NULL, outcome TEXT NOT NULL, timestamp TEXT NOT NULL, reason TEXT NOT NULL)')
            db.execute("CREATE TRIGGER audit_no_update BEFORE UPDATE ON audit BEGIN SELECT RAISE(ABORT,'append-only audit'); END")
            db.execute("CREATE TRIGGER audit_no_delete BEFORE DELETE ON audit BEGIN SELECT RAISE(ABORT,'append-only audit'); END")
        return journal

    @contextmanager
    def _transaction(self):
        with closing(sqlite3.connect(self.path.as_uri()+'?mode=rw',uri=True,timeout=1)) as db:
            db.execute('PRAGMA synchronous=FULL')
            db.execute('BEGIN IMMEDIATE')
            try:
                yield db
                db.commit()
            except BaseException:
                db.rollback()
                raise

    def _state(self, db):
        if db.execute('SELECT version,binding FROM metadata').fetchall() != [(SCHEMA,self.binding)]:
            raise JournalBlocked('Journal identity or schema mismatch')
        db.execute('SELECT sequence,token,number,requested,previous,observed,event,outcome,timestamp,reason FROM audit LIMIT 0')
        triggers = {r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='trigger' AND tbl_name='audit'")}
        if not {'audit_no_update','audit_no_delete'} <= triggers:
            raise JournalBlocked('Missing audit protections')
        rows = db.execute('SELECT token,number,requested,status FROM state WHERE singleton=1').fetchall()
        if len(rows) != 1 or rows[0][3] not in ('clear','pending','uncertain','mismatch'):
            raise JournalBlocked('Invalid journal state')
        row = rows[0]
        latest = db.execute('SELECT token,number,requested,event,outcome FROM audit ORDER BY sequence DESC LIMIT 1').fetchone()
        if latest is None:
            if row != (None,None,None,'clear'):
                raise JournalBlocked('State has no audit event')
        else:
            if tuple(row[:3]) != tuple(latest[:3]):
                raise JournalBlocked('State/audit identity mismatch')
            states = {('reserved','pending'):'pending', ('completed','confirmed'):'clear',
                      ('completed','unchanged'):'clear', ('completed','rejected'):'clear',
                      ('completed','uncertain'):'uncertain', ('completed','mismatch'):'mismatch'}
            if states.get(tuple(latest[3:])) != row[3]:
                raise JournalBlocked('State/audit status mismatch')
            try:
                validate_candidate('SP',row[1],Decimal(row[2]))
            except Exception as exc:
                raise JournalBlocked('Invalid persisted parameter') from exc
        return row

    @staticmethod
    def _append(db, token, number, requested, event, outcome, previous=None, observed=None, reason=''):
        db.execute('INSERT INTO audit (token,number,requested,previous,observed,event,outcome,timestamp,reason) VALUES (?,?,?,?,?,?,?,?,?)', (
            token, number, str(requested), None if previous is None else str(previous),
            None if observed is None else str(observed), event, outcome,
            datetime.now(timezone.utc).isoformat(), reason))

    def execute_reserved(self, number, requested, operation):
        """Internal transaction primitive; caller must own engine lock and authorize.

        The reservation is durable before invoking operation. No automatic
        recovery/reconciliation; unknown exceptions leave a pending record.
        """
        requested = validate_candidate('SP',number,requested)
        token = uuid4().hex
        with self._transaction() as db:
            if self._state(db)[3] != 'clear':
                raise JournalBlocked('Reconciliation required')
            db.execute("UPDATE state SET token=?,number=?,requested=?,status='pending' WHERE singleton=1", (token,number,str(requested)))
            self._append(db,token,number,requested,'reserved','pending')
        with self._transaction() as db:
            row = self._state(db)
            if row != (token,number,str(requested),'pending'):
                raise JournalBlocked('Reservation lost')
            result = operation()
            if type(result) is not Result or result.requested != requested:
                raise JournalBlocked('Invalid transaction result')
            if result.outcome in (Outcome.CONFIRMED,Outcome.UNCHANGED) and result.observed != requested:
                raise JournalBlocked('Invalid successful readback')
            status = {Outcome.CONFIRMED:'clear',Outcome.UNCHANGED:'clear',Outcome.REJECTED:'clear',
                      Outcome.UNCERTAIN:'uncertain',Outcome.MISMATCH:'mismatch'}[result.outcome]
            db.execute('UPDATE state SET status=? WHERE singleton=1',(status,))
            self._append(db,token,number,requested,'completed',result.outcome.value,
                         result.previous,result.observed,result.reason)
        return result

    def snapshot(self):
        """Read-only sanitized diagnostics. Never creates or repairs a database."""
        try:
            if not self.path.exists():
                return unknown_snapshot('missing')
            with closing(sqlite3.connect(self.path.as_uri()+'?mode=ro',uri=True,timeout=1)) as db:
                db.execute('PRAGMA query_only=ON')
                db.execute('BEGIN')
                row = self._state(db)
                counts = dict(db.execute("SELECT outcome,COUNT(*) FROM audit WHERE event='completed' GROUP BY outcome"))
                if not counts.keys() <= set(COUNTERS[:5]):
                    raise JournalBlocked('Invalid completion history')
                last = db.execute("SELECT outcome,number FROM audit WHERE event='completed' ORDER BY sequence DESC LIMIT 1").fetchone()
                confirmed = db.execute("SELECT number,timestamp FROM audit WHERE event='completed' AND outcome='confirmed' ORDER BY sequence DESC LIMIT 1").fetchone()
                reserved = db.execute("SELECT COUNT(*) FROM audit WHERE event='reserved'").fetchone()[0]
                return dict(journal_health='available', reconciliation_required=row[3]!='clear', transaction_state=row[3],
                            last_outcome=last[0] if last else None,last_parameter=last[1] if last else None,
                            last_confirmed_parameter=confirmed[0] if confirmed else None,
                            last_confirmed_at=confirmed[1] if confirmed else None,
                            reserved=reserved,reconciled=0,**{k:counts.get(k,0) for k in COUNTERS[:5]})
        except (sqlite3.Error, JournalBlocked, OSError):
            return unknown_snapshot('unavailable')
