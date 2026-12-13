"""Offline persistent reconciliation prototype; no live controller access."""
from contextlib import contextmanager
from pathlib import Path
import sqlite3
import os
from uuid import uuid4
from datetime import datetime, timezone
from simulate_native_protocol import ProtocolSimulation, FixtureWire, parse_frame
from simulate_native_write import Outcome, validate_candidate


class JournalBlocked(RuntimeError):
    pass


class Journal:
    def __init__(self, path):
        self.path = Path(path).resolve()

    @classmethod
    def initialize(cls, path):
        """Explicit first-time provisioning only; never use as automatic recovery."""
        journal = cls(path)
        fd = os.open(journal.path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        os.close(fd)
        with journal._transaction() as db:
            db.execute('CREATE TABLE state (singleton INTEGER PRIMARY KEY CHECK(singleton=1), token TEXT, number INTEGER, requested TEXT, status TEXT NOT NULL, observed TEXT)')
            db.execute("INSERT INTO state VALUES (1,NULL,NULL,NULL,'clear',NULL)")
            db.execute("CREATE TABLE audit (sequence INTEGER PRIMARY KEY AUTOINCREMENT, token TEXT NOT NULL, number INTEGER NOT NULL, requested TEXT NOT NULL, previous TEXT, observed TEXT, event TEXT NOT NULL, outcome TEXT NOT NULL, timestamp TEXT NOT NULL, reason TEXT NOT NULL)")
            db.execute("CREATE TRIGGER audit_no_update BEFORE UPDATE ON audit BEGIN SELECT RAISE(ABORT,'append-only audit'); END")
            db.execute("CREATE TRIGGER audit_no_delete BEFORE DELETE ON audit BEGIN SELECT RAISE(ABORT,'append-only audit'); END")
        return journal

    @contextmanager
    def _transaction(self):
        # mode=rw refuses missing files. SQLite serializes competing reservations.
        db = sqlite3.connect(self.path.as_uri() + '?mode=rw', uri=True, timeout=1)
        try:
            db.execute('PRAGMA synchronous=FULL')
            db.execute('BEGIN IMMEDIATE')
            yield db
            db.commit()
        except BaseException:
            db.rollback()
            raise
        finally:
            db.close()

    @staticmethod
    def _state(db):
        # Missing audit schema is a fail-closed condition, not an implicit migration.
        db.execute('SELECT sequence,token,number,requested,previous,observed,event,outcome,timestamp,reason FROM audit LIMIT 0')
        triggers = {r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='trigger' AND tbl_name='audit'")}
        if not {'audit_no_update','audit_no_delete'} <= triggers:
            raise JournalBlocked('Missing audit protection')
        row = db.execute('SELECT token,number,requested,status,observed FROM state WHERE singleton=1').fetchone()
        if row is None or row[3] not in {'clear','pending','uncertain','mismatch'}:
            raise JournalBlocked('Missing or invalid journal state')
        if row[3] != 'clear' and (not row[0] or row[1] not in (69,71,72)):
            raise JournalBlocked('Invalid pending record')
        return row

    def state(self):
        with self._transaction() as db:
            return self._state(db)

    @staticmethod
    def _append(db, token, number, requested, event, outcome, previous=None, observed=None, reason=''):
        db.execute('INSERT INTO audit (token,number,requested,previous,observed,event,outcome,timestamp,reason) VALUES (?,?,?,?,?,?,?,?,?)', (
            token, number, str(requested), None if previous is None else str(previous),
            None if observed is None else str(observed), event, outcome,
            datetime.now(timezone.utc).isoformat(), reason))

    def history(self, *, after=0, limit=100):
        """Ordered, bounded audit snapshot; no state changes."""
        if type(after) is not int or after < 0 or type(limit) is not int or not 1 <= limit <= 1000:
            raise ValueError('Invalid history page')
        with self._transaction() as db:
            self._state(db)
            db.row_factory = sqlite3.Row
            return tuple(dict(row) for row in db.execute('SELECT * FROM audit WHERE sequence > ? ORDER BY sequence LIMIT ?', (after, limit)))

    def reserve(self, number, value):
        requested = validate_candidate('SP', number, value)
        token = uuid4().hex
        with self._transaction() as db:
            if self._state(db)[3] != 'clear':
                raise JournalBlocked('Reconciliation required')
            db.execute("UPDATE state SET token=?,number=?,requested=?,status='pending',observed=NULL WHERE singleton=1", (token,number,str(requested)))
            self._append(db, token, number, requested, "reserved", "pending")
        return token

    def _finish(self, db, token, result):
        row = self._state(db)
        if row[0] != token or row[3] != 'pending':
            raise JournalBlocked('Reservation mismatch')
        status = {Outcome.CONFIRMED:'clear', Outcome.UNCHANGED:'clear', Outcome.REJECTED:'clear', Outcome.UNCERTAIN:'uncertain', Outcome.MISMATCH:'mismatch'}[result.outcome]
        db.execute('UPDATE state SET status=?,observed=? WHERE singleton=1', (status, None if result.observed is None else str(result.observed)))

        # Record the outcome in the same commit as the state transition.
        self._append(db, token, row[1], row[2], 'completed', result.outcome.value,
                     result.previous, result.observed, result.reason)

    def reconcile_fixture(self, token, wire, *, acknowledged=False, expected_observed=None):
        """Explicit review of a fresh fixture read; never sends a modification."""
        if acknowledged is not True or type(wire) is not FixtureWire or wire.events:
            raise JournalBlocked('Explicit acknowledgement and unused fixture required')
        from time import monotonic
        with self._transaction() as db:
            row = self._state(db)
            if row[0] != token or row[3] == 'clear':
                raise JournalBlocked('No matching unresolved transaction')
            number = row[1]
            response = parse_frame(wire.exchange(f'SP,NR={number}', monotonic()+15, monotonic), number)
            if not response.strong:
                raise JournalBlocked('Weak reconciliation response')
            if response.value != validate_candidate('SP', number, expected_observed):
                raise JournalBlocked('Observed value differs from explicit review')
            db.execute("UPDATE state SET status='clear',observed=? WHERE singleton=1", (str(response.value),))
            self._append(db, token, number, row[2], "reconciled", "clear", observed=response.value)
            return response.value


class JournaledSimulation:
    def __init__(self, journal, simulation):
        if type(simulation) is not ProtocolSimulation or type(simulation.wire) is not FixtureWire:
            raise TypeError('Fixture simulation required')
        self.journal, self.simulation = journal, simulation

    def execute(self, number, value):
        # Conservative reservation precedes even pre-read. Unexpected exceptions
        # leave pending intact; no finally block may clear it.
        token = self.journal.reserve(number, value)
        # Hold a database write lock for the entire simulated operation. A
        # reconciliation in the reservation-to-lock gap cannot authorize a write:
        # the token and pending state are rechecked before any exchange.
        with self.journal._transaction() as db:
            row = self.journal._state(db)
            if row[0] != token or row[3] != 'pending':
                raise JournalBlocked('Reservation lost before execution')
            result = self.simulation.execute(number, value)
            self.journal._finish(db, token, result)
        return result
