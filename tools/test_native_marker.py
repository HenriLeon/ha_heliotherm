"""Offline marker consistency tests; never contact a controller."""
from contextlib import closing
from decimal import Decimal
import json
from pathlib import Path
import sqlite3
import tempfile
import unittest

from test_native_runtime import RuntimeJournal, endpoint_binding, Outcome, Result, JournalBlocked


class MarkerTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / 'journal.sqlite3'
        self.marker = self.path.with_name(self.path.name + '.provisioned')
        self.binding = endpoint_binding('entry', 'offline', 502)
        self.journal = RuntimeJournal(self.path, self.binding)
        self.journal.provision_once('admin')
        self.original = self.marker.read_bytes()

    def assert_blocked(self):
        before = self.path.read_bytes()
        self.assertEqual(self.journal.snapshot()['journal_health'], 'unavailable')
        with self.assertRaises(JournalBlocked):
            self.journal.execute_reserved(69, 20, lambda: self.fail('unexpected operation'))
        with self.assertRaises(JournalBlocked):
            self.journal.reconciliation_record()
        with self.assertRaises(JournalBlocked):
            self.journal.reconcile('token', 20, 'admin', lambda n: self.fail('unexpected readback'))
        self.assertEqual(self.path.read_bytes(), before)

    def test_existing_format_compatible(self):
        self.assertEqual(self.journal.snapshot()['journal_health'], 'available')
        data = json.loads(self.original)
        self.assertEqual(set(data), {'binding', 'actor', 'timestamp'})
        self.assertEqual(RuntimeJournal(self.path, self.binding).snapshot()['transaction_state'], 'clear')

    def test_missing_marker(self):
        self.marker.unlink()
        self.assert_blocked()
        with self.assertRaises(FileExistsError):
            self.journal.provision_once('admin')

    def test_invalid_marker_contents(self):
        original = json.loads(self.original)
        for raw in (b'{', b'\xff', b'[]', b'{}', b' ' * 4097,
                    b'{"binding":"a","binding":"b","actor":"admin","timestamp":"2020-01-01T00:00:00+00:00"}'):
            with self.subTest(raw=raw[:30]):
                self.marker.write_bytes(raw)
                self.assert_blocked()
        for change in ({'binding':'0'*64}, {'actor':'other'}, {'timestamp':'2020-01-01'},
                       {'timestamp':'9999-01-01T00:00:00+00:00'}, {'timestamp':None},
                       {'extra':True}):
            with self.subTest(change=change):
                self.marker.write_text(json.dumps({**original, **change}), encoding='utf-8')
                self.assert_blocked()

    def test_marker_loss_during_operation_preserves_pending(self):
        def operation():
            self.marker.unlink()
            return Result(Outcome.CONFIRMED, Decimal('19'), Decimal('20'), Decimal('20'))
        with self.assertRaises(JournalBlocked):
            self.journal.execute_reserved(69, 20, operation)
        self.marker.write_bytes(self.original)  # temporary fixture only
        self.assertEqual(self.journal.snapshot()['transaction_state'], 'pending')

    def test_marker_loss_during_readback_preserves_pending(self):
        self.journal.execute_reserved(69, 20, lambda: Result(Outcome.UNCERTAIN, requested=Decimal('20')))
        token = self.journal.reconciliation_record()[0]
        def readback(number):
            self.marker.unlink()
            return Decimal('20')
        with self.assertRaises(JournalBlocked):
            self.journal.reconcile(token, 20, 'admin', readback)
        self.marker.write_bytes(self.original)  # temporary fixture only
        snap = self.journal.snapshot()
        self.assertEqual(snap['transaction_state'], 'uncertain')
        self.assertEqual(snap['reconciled'], 0)

    def test_metadata_actor_mismatch(self):
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("UPDATE metadata SET provisioned_by='other'")
        self.assert_blocked()


if __name__ == '__main__':
    unittest.main(verbosity=2)
