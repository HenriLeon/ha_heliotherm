"""Deterministic transaction tests: no network or hardware."""
import unittest
from decimal import Decimal
from simulate_native_write import FakeController, Simulation, Outcome
from native_write_policy import APPROVED_WRITES, authorize_write

A = ('SP', 69)
B = ('SP', 71)

class TransactionTests(unittest.TestCase):
    def setup_fake(self, fault=None, approved=(A,), limits=None):
        fake = FakeController({A: 20, B: 3}, fault)
        return fake, Simulation(fake, approved=approved, limits={A: (18, 22), B: (2, 4)} if limits is None else limits)

    def test_confirmed(self):
        f,s = self.setup_fake()
        r = s.execute(*A, 20.5)
        self.assertEqual((r.outcome,r.previous,r.requested,r.observed), (Outcome.CONFIRMED,20,Decimal('20.5'),Decimal('20.5')))
        self.assertEqual(f.events,[('read',A),('write',A),('readback',A)])

    def test_unchanged(self):
        f,s = self.setup_fake()
        self.assertEqual(s.execute(*A,20).outcome,Outcome.UNCHANGED)
        self.assertEqual(f.events,[('read',A)])

    def test_default_deny(self):
        f,s = self.setup_fake(approved=())
        self.assertEqual(s.execute(*A,21).outcome,Outcome.REJECTED)
        self.assertEqual(f.events,[])
        self.assertFalse(APPROVED_WRITES)
        with self.assertRaises(PermissionError): authorize_write(*A,21)

    def test_invalid_requests(self):
        f,s = self.setup_fake()
        for args in ((*A,22.1),(*A,20.15),(*A,20.1),(*A,True),('SP',83,50),('SP',415,0)):
            self.assertEqual(s.execute(*args).outcome,Outcome.REJECTED)
        self.assertEqual(f.events,[])

    def test_missing_limits(self):
        f,s = self.setup_fake(limits={})
        self.assertEqual(s.execute(*A,21).outcome,Outcome.REJECTED)
        self.assertFalse(f.events)

    def test_pre_read_failure(self):
        f,s = self.setup_fake('pre_read')
        self.assertEqual(s.execute(*A,21).outcome,Outcome.REJECTED)
        self.assertEqual(f.events,[('read',A)])

    def test_invalid_current_value(self):
        f,s = self.setup_fake(); f.values[A] = float('nan')
        self.assertEqual(s.execute(*A,21).outcome,Outcome.REJECTED)
        self.assertEqual(f.events,[('read',A)])

    def test_send_failures(self):
        for fault,actual in [('send_before_apply',20),('send_after_apply',21)]:
            f,s = self.setup_fake(fault)
            self.assertEqual(s.execute(*A,21).outcome,Outcome.UNCERTAIN)
            self.assertEqual(f.values[A],actual)
            self.assertEqual(f.events,[('read',A),('write',A)])
            self.assertEqual(s.execute(*A,21).outcome,Outcome.REJECTED)
            self.assertEqual(len(f.events),2)

    def test_readback_failures(self):
        for fault in ('readback','invalid_readback'):
            f,s = self.setup_fake(fault)
            self.assertEqual(s.execute(*A,21).outcome,Outcome.UNCERTAIN)
            self.assertEqual(f.events,[('read',A),('write',A),('readback',A)])

    def test_mismatch(self):
        f,s = self.setup_fake('mismatch')
        r=s.execute(*A,21)
        self.assertEqual((r.outcome,r.observed),(Outcome.MISMATCH,20))
        self.assertEqual(f.events,[('read',A),('write',A),('readback',A)])

    def test_reconciliation(self):
        f,s = self.setup_fake('send_after_apply',approved=(A,B))
        s.execute(*A,21)
        self.assertEqual(s.execute(*B,4).outcome,Outcome.REJECTED)
        f.fault='pre_read'
        with self.assertRaises(TimeoutError): s.reconcile(*A)
        self.assertIn(A,s.reconciliation_required)
        f.fault=None
        self.assertEqual(s.reconcile(*A),21)
        self.assertEqual(s.execute(*A,21).outcome,Outcome.UNCHANGED)
        self.assertEqual(sum(e[0]=='write' for e in f.events),1)

    def test_no_real_transport(self):
        with self.assertRaises(TypeError): Simulation(object())
        class Other(FakeController): pass
        with self.assertRaises(TypeError): Simulation(Other({}))

if __name__ == '__main__': unittest.main(verbosity=2)
