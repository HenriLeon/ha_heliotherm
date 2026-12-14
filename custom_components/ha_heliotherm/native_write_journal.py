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
SCHEMA = 2


def endpoint_binding(entry_id, host, port):
    """Logical configuration binding, not verified controller serial identity."""
    if not isinstance(entry_id,str) or not entry_id or not isinstance(host,str) or not host.strip():
        raise ValueError('Invalid configuration identity')
    if type(port) is not int or not 1 <= port <= 65535:
        raise ValueError('Invalid port')
    return sha256(json.dumps([entry_id, host.strip().casefold(), port], separators=(',',':')).encode()).hexdigest()


def validate_actor(actor):
    if type(actor) is not str or not 1 <= len(actor) <= 128 or not actor.isascii() or not all(c.isalnum() or c in '_-' for c in actor):
        raise PermissionError('Explicit authenticated actor required')
    return actor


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
    def initialize(cls, path, binding, *, actor, _marker_created=False):
        """Explicit first-time provisioning for tests/future setup; no HA caller."""
        actor = validate_actor(actor)
        journal = cls(path, binding)
        if not _marker_created:
            return journal.provision_once(actor)
        journal._validate_marker(actor=actor)
        fd = os.open(journal.path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        os.close(fd)
        with journal._transaction() as db:
            db.execute('CREATE TABLE metadata (version INTEGER NOT NULL, binding TEXT NOT NULL, provisioned_by TEXT NOT NULL, provisioned_at TEXT NOT NULL)')
            db.execute('INSERT INTO metadata VALUES (?,?,?,?)', (SCHEMA,binding,actor,datetime.now(timezone.utc).isoformat()))
            db.execute('CREATE TABLE state (singleton INTEGER PRIMARY KEY CHECK(singleton=1), token TEXT, number INTEGER, requested TEXT, status TEXT NOT NULL)')
            db.execute("INSERT INTO state VALUES (1,NULL,NULL,NULL,'clear')")
            db.execute('CREATE TABLE audit (sequence INTEGER PRIMARY KEY AUTOINCREMENT, token TEXT NOT NULL, number INTEGER NOT NULL, requested TEXT NOT NULL, previous TEXT, observed TEXT, event TEXT NOT NULL, outcome TEXT NOT NULL, timestamp TEXT NOT NULL, reason TEXT NOT NULL)')
            db.execute("CREATE TRIGGER audit_no_update BEFORE UPDATE ON audit BEGIN SELECT RAISE(ABORT,'append-only audit'); END")
            db.execute("CREATE TRIGGER audit_no_delete BEFORE DELETE ON audit BEGIN SELECT RAISE(ABORT,'append-only audit'); END")
        return journal

    def provision_once(self, actor):
        """Explicit first creation with a durable no-reprovision marker.

        Marker and database are separate files. Loss of both or restoration of
        an older complete backup is NOT detectable by this mechanism.
        A failed provisioning attempt leaves the marker in place and blocks retry.
        """
        actor = validate_actor(actor)
        if os.path.lexists(self.path):
            raise FileExistsError('Existing journal must not be overwritten')
        marker = self.path.with_name(self.path.name + '.provisioned')
        fd = os.open(marker, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        with os.fdopen(fd, 'w', encoding='utf-8') as stream:
            json.dump({'binding':self.binding, 'actor':actor,
                       'timestamp':datetime.now(timezone.utc).isoformat()}, stream)
            stream.flush()
            os.fsync(stream.fileno())
        if hasattr(os, 'O_DIRECTORY'):
            parent_fd = os.open(self.path.parent, os.O_RDONLY | os.O_DIRECTORY)
            try:
                os.fsync(parent_fd)
            finally:
                os.close(parent_fd)
        return self.initialize(self.path, self.binding, actor=actor, _marker_created=True)

    def _validate_marker(self, *, actor, timestamp=None):
        """Validate the existing Sprint 3B marker without repairing it.

        Its timestamp precedes database creation, so equality is not required.
        This is a consistency check, not an authenticated anti-rollback seal.
        """
        marker = self.path.with_name(self.path.name + '.provisioned')
        try:
            if marker.is_symlink() or not marker.is_file():
                raise ValueError('Missing or nonregular provisioning marker')
            with marker.open('rb') as stream:
                raw = stream.read(4097)
            if len(raw) > 4096:
                raise ValueError('Oversized provisioning marker')

            def unique_pairs(pairs):
                result = {}
                for key, value in pairs:
                    if key in result:
                        raise ValueError('Duplicate marker field')
                    result[key] = value
                return result

            data = json.loads(raw.decode('utf-8'), object_pairs_hook=unique_pairs)
            if type(data) is not dict or set(data) != {'binding', 'actor', 'timestamp'}:
                raise ValueError('Invalid marker fields')
            if data['binding'] != self.binding or validate_actor(data['actor']) != actor:
                raise ValueError('Marker binding or actor mismatch')
            created = datetime.fromisoformat(data['timestamp'])
            if created.utcoffset() is None:
                raise ValueError('Marker timestamp must be timezone aware')
            if timestamp is not None and created > datetime.fromisoformat(timestamp):
                raise ValueError('Marker timestamp is later than journal provisioning')
        except (OSError, ValueError, TypeError, PermissionError, OverflowError, RecursionError) as exc:
            raise JournalBlocked('Invalid provisioning marker') from exc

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
        actor, timestamp = db.execute('SELECT provisioned_by,provisioned_at FROM metadata').fetchone()
        try:
            validate_actor(actor)
            if datetime.fromisoformat(timestamp).utcoffset() is None:
                raise ValueError('Invalid provisioning timestamp')
        except (ValueError, TypeError, PermissionError) as exc:
            raise JournalBlocked('Invalid provisioning record') from exc
        self._validate_marker(actor=actor, timestamp=timestamp)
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
                      ('completed','uncertain'):'uncertain', ('completed','mismatch'):'mismatch',
                      ('reconciled','reconciled'):'clear'}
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

    def execute_reserved(self, number, requested, operation, *, actor=None):
        """Internal transaction primitive; caller must own engine lock and authorize.

        The reservation is durable before invoking operation. No automatic
        recovery/reconciliation; unknown exceptions leave a pending record.
        """
        requested = validate_candidate('SP',number,requested)
        reason = '' if actor is None else json.dumps({'actor':validate_actor(actor)},separators=(',',':'))
        token = uuid4().hex
        with self._transaction() as db:
            if self._state(db)[3] != 'clear':
                raise JournalBlocked('Reconciliation required')
            db.execute("UPDATE state SET token=?,number=?,requested=?,status='pending' WHERE singleton=1", (token,number,str(requested)))
            self._append(db,token,number,requested,'reserved','pending',reason=reason)
        with self._transaction() as db:
            row = self._state(db)
            if row != (token,number,str(requested),'pending'):
                raise JournalBlocked('Reservation lost')
            result = operation()
            self._state(db)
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

    def reconciliation_record(self):
        """Internal review metadata only; never included in public diagnostics."""
        with closing(sqlite3.connect(self.path.as_uri()+'?mode=ro',uri=True,timeout=1)) as db:
            db.execute('BEGIN')
            token, number, requested, status = self._state(db)
            if status == 'clear':
                raise JournalBlocked('No unresolved transaction')
            return token, number, Decimal(requested), status

    def reconcile(self, token, reviewed_value, actor, readback):
        """Internal primitive: caller owns engine lock and authenticated actor.

        readback(number) must perform a new strictly verified read-only session.
        No automatic retry, write, rollback, or reinterpretation of old outcome.
        """
        actor = validate_actor(actor)
        if type(token) is not str or not token:
            raise JournalBlocked('Explicit review token required')
        with self._transaction() as db:
            current, number, requested, status = self._state(db)
            if status == 'clear' or current != token:
                raise JournalBlocked('Review token stale or transaction resolved')
            reviewed = validate_candidate('SP',number,reviewed_value)
            observed = validate_candidate('SP',number,readback(number))
            self._state(db)
            if reviewed != observed:
                raise JournalBlocked('Fresh readback differs from reviewed value')
            db.execute("UPDATE state SET status='clear' WHERE singleton=1")
            self._append(db,token,number,requested,'reconciled','reconciled',
                         observed=observed,reason=json.dumps({'actor':actor,'reviewed':str(reviewed)},separators=(',',':')))
        return observed

    def snapshot(self):
        """Read-only sanitized diagnostics. Never creates or repairs a database."""
        try:
            if not self.path.exists():
                marker = self.path.with_name(self.path.name + '.provisioned')
                return unknown_snapshot('missing_after_provisioning' if os.path.lexists(marker) else 'missing')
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
                            reserved=reserved,reconciled=db.execute("SELECT COUNT(*) FROM audit WHERE event='reconciled' AND outcome='reconciled'").fetchone()[0],
                            **{k:counts.get(k,0) for k in COUNTERS[:5]})
        except (sqlite3.Error, JournalBlocked, OSError):
            return unknown_snapshot('unavailable')
