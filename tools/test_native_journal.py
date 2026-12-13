import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from simulate_native_journal import Journal, JournalBlocked, JournaledSimulation
from simulate_native_protocol import FixtureWire, ProtocolSimulation, WEAK
from simulate_native_write import Outcome
from test_native_protocol import frame

class JournalTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name)/'state.sqlite'
        self.j = Journal.initialize(self.path)
    def sim(self, replies, **kw):
        return ProtocolSimulation(FixtureWire(replies, **kw), approved={('SP',69)}, limits={('SP',69):(18,22)})
    def test_confirmed(self):
        s=self.sim([frame(),frame('20.5'),frame('20.5')])
        self.assertEqual(JournaledSimulation(self.j,s).execute(69,20.5).outcome,Outcome.CONFIRMED)
        self.assertEqual(Journal(self.path).state()[3],'clear')
    def test_pending_restart(self):
        token=self.j.reserve(69,20.5)
        j=Journal(self.path)
        self.assertEqual(j.state()[0],token)
        s=self.sim([])
        with self.assertRaises(JournalBlocked): JournaledSimulation(j,s).execute(69,21)
        self.assertEqual(s.wire.events,[])
    def test_uncertain_restart(self):
        s=self.sim([frame()],short_at=2)
        self.assertEqual(JournaledSimulation(self.j,s).execute(69,20.5).outcome,Outcome.UNCERTAIN)
        self.assertEqual(Journal(self.path).state()[3],'uncertain')
    def test_mismatch_restart(self):
        s=self.sim([frame(),frame(),frame()])
        self.assertEqual(JournaledSimulation(self.j,s).execute(69,20.5).outcome,Outcome.MISMATCH)
        self.assertEqual(Journal(self.path).state()[3],'mismatch')
    def test_reconcile(self):
        token=self.j.reserve(69,20.5); wire=FixtureWire([frame('20.5')])
        self.assertEqual(str(self.j.reconcile_fixture(token,wire,acknowledged=True,expected_observed=20.5)),'20.5')
        self.assertEqual(wire.events,['SP,NR=69'])
        self.assertEqual(self.j.state()[3],'clear')
    def test_wrong_token_or_no_ack(self):
        token=self.j.reserve(69,20.5); wire=FixtureWire([frame()])
        for t,a in [('bad',True),(token,False)]:
            with self.assertRaises(JournalBlocked): self.j.reconcile_fixture(t,wire,acknowledged=a)
        self.assertFalse(wire.events)
    def test_weak_reconciliation(self):
        token=self.j.reserve(69,20.5)
        with self.assertRaises(JournalBlocked): self.j.reconcile_fixture(token,FixtureWire([frame(header=next(iter(WEAK)))]),acknowledged=True)
        self.assertEqual(self.j.state()[3],'pending')
    def test_missing_or_corrupt(self):
        for path in [Path(self.tmp.name)/'missing',Path(self.tmp.name)/'corrupt']:
            if path.name=='corrupt': path.write_bytes(b'not sqlite')
            s=self.sim([])
            with self.assertRaises(Exception): JournaledSimulation(Journal(path),s).execute(69,20.5)
            self.assertFalse(s.wire.events)
    def test_no_reinitialize(self):
        self.j.reserve(69,20.5)
        with self.assertRaises(FileExistsError): Journal.initialize(self.path)
        self.assertEqual(self.j.state()[3],'pending')
    def test_finish_failure_keeps_pending(self):
        s=self.sim([frame(),frame('20.5'),frame('20.5')])
        with patch.object(self.j,'_finish',side_effect=OSError('fixture disk failure')):
            with self.assertRaises(OSError): JournaledSimulation(self.j,s).execute(69,20.5)
        self.assertEqual(Journal(self.path).state()[3],'pending')
    def test_rejected_and_unchanged(self):
        for v,outcome in [(23,Outcome.REJECTED),(20,Outcome.UNCHANGED)]:
            s=self.sim([frame()]); self.assertEqual(JournaledSimulation(self.j,s).execute(69,v).outcome,outcome)
            self.assertEqual(self.j.state()[3],'clear')
    def test_competing_reservation(self):
        self.j.reserve(69,20.5)
        with self.assertRaises(JournalBlocked): Journal(self.path).reserve(69,21)

    def test_review_value_must_match(self):
        token=self.j.reserve(69,20.5)
        with self.assertRaises(JournalBlocked):
            self.j.reconcile_fixture(token,FixtureWire([frame('20.5')]),acknowledged=True,expected_observed=20)
        self.assertEqual(self.j.state()[3],'pending')
    def test_reconciled_reservation_cannot_execute(self):
        original=self.j.reserve
        def reserve_and_reconcile(number,value):
            token=original(number,value)
            self.j.reconcile_fixture(token,FixtureWire([frame()]),acknowledged=True,expected_observed=20)
            return token
        s=self.sim([])
        with patch.object(self.j,'reserve',side_effect=reserve_and_reconcile):
            with self.assertRaises(JournalBlocked): JournaledSimulation(self.j,s).execute(69,20.5)
        self.assertFalse(s.wire.events)
    def test_reconciliation_cannot_interrupt_active_transaction(self):
        import sqlite3
        token=self.j.reserve(69,20.5)
        wire=FixtureWire([frame()])
        with self.j._transaction():
            with self.assertRaises(sqlite3.OperationalError):
                Journal(self.path).reconcile_fixture(token,wire,acknowledged=True,expected_observed=20)
        self.assertFalse(wire.events)
        self.assertEqual(self.j.state()[3],'pending')

if __name__=='__main__': unittest.main(verbosity=2)
