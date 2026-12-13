import tempfile
import unittest
from pathlib import Path
from simulate_native_journal import Journal, JournaledSimulation
from simulate_native_protocol import FixtureWire, ProtocolSimulation
from simulate_native_diagnostics import snapshot
from test_native_protocol import frame

class DiagnosticsTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name)/'journal.sqlite'
        self.j = Journal.initialize(self.path)

    def execute(self, replies, value=20.5, **kwargs):
        sim = ProtocolSimulation(FixtureWire(replies, **kwargs), approved={('SP',69)}, limits={('SP',69):(18,22)})
        return JournaledSimulation(self.j, sim).execute(69, value)

    def test_empty(self):
        s = snapshot(self.j)
        self.assertEqual((s.journal_health,s.state,s.confirmed,s.reserved),('available','clear',0,0))
        self.assertFalse(s.reconciliation_required)
        self.assertFalse(s.write_authorized)
        self.assertIsNone(s.last_confirmed_at)

    def test_confirmed(self):
        self.execute([frame(),frame('20.5'),frame('20.5')])
        s = snapshot(self.j)
        self.assertEqual((s.confirmed,s.last_outcome,s.last_confirmed_parameter),(1,'confirmed',69))
        self.assertIsNotNone(s.last_confirmed_at)
        self.assertFalse(s.write_authorized)

    def test_counters_and_reopen(self):
        self.execute([frame()],20)
        self.execute([],23)
        s = snapshot(Journal(self.path))
        self.assertEqual((s.unchanged,s.rejected,s.reserved,s.last_outcome),(1,1,2,'rejected'))

    def test_pending(self):
        self.j.reserve(69,20.5)
        s = snapshot(self.j)
        self.assertTrue(s.reconciliation_required)
        self.assertEqual((s.state,s.reserved,s.confirmed),('pending',1,0))
        self.assertIsNone(s.last_outcome)

    def test_uncertain_reconciliation(self):
        self.execute([frame()],short_at=2)
        s = snapshot(self.j)
        self.assertTrue(s.reconciliation_required)
        self.assertEqual(s.uncertain,1)
        self.j.reconcile_fixture(self.j.state()[0],FixtureWire([frame('20.5')]),acknowledged=True,expected_observed=20.5)
        s = snapshot(self.j)
        self.assertEqual((s.uncertain,s.reconciled,s.confirmed),(1,1,0))
        self.assertFalse(s.reconciliation_required)
        self.assertFalse(s.write_authorized)

    def test_mismatch(self):
        self.execute([frame(),frame(),frame()])
        s = snapshot(self.j)
        self.assertEqual((s.mismatch,s.state),(1,'mismatch'))
        self.assertTrue(s.reconciliation_required)

    def test_missing(self):
        p = self.path.with_name('missing.sqlite')
        s = snapshot(Journal(p))
        self.assertEqual(s.journal_health,'unavailable')
        self.assertFalse(p.exists())
        self.assertIsNone(s.reconciliation_required)
        self.assertIsNone(s.confirmed)
        self.assertFalse(s.write_authorized)

    def test_corrupt(self):
        p = self.path.with_name('corrupt.sqlite'); p.write_bytes(b'bad')
        self.assertEqual(snapshot(Journal(p)).journal_health,'unavailable')
        self.assertEqual(p.read_bytes(),b'bad')

    def test_missing_schema(self):
        with self.j._transaction() as db: db.execute('DROP TABLE audit')
        self.assertEqual(snapshot(self.j).journal_health,'unavailable')

    def test_missing_trigger(self):
        with self.j._transaction() as db: db.execute('DROP TRIGGER audit_no_update')
        self.assertEqual(snapshot(self.j).journal_health,'unavailable')

    def test_snapshot_no_mutation(self):
        self.j.reserve(69,20.5)
        before = self.path.read_bytes()
        self.assertEqual(snapshot(self.j),snapshot(self.j))
        self.assertEqual(self.path.read_bytes(),before)

    def test_last_confirmed_not_last_attempt(self):
        self.execute([frame(),frame('20.5'),frame('20.5')])
        first = snapshot(self.j)
        self.execute([],23)
        s = snapshot(self.j)
        self.assertEqual(s.last_confirmed_at,first.last_confirmed_at)
        self.assertEqual(s.last_outcome,'rejected')

if __name__ == '__main__': unittest.main(verbosity=2)
