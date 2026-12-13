"""Shared engine lock tests using only the existing offline fixtures."""
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from test_native_polling import NativePollingEngine, PollSettings, FakeHeatpump, load_catalogue
from test_native_protocol import frame
from simulate_native_protocol import FixtureWire, ProtocolSimulation, Outcome


class SessionLockTests(unittest.TestCase):
    def setUp(self):
        self.index = load_catalogue()
        self.hp = FakeHeatpump(self.index)
        self.engine = NativePollingEngine(lambda timeout: self.hp, PollSettings(delay_ms=0))

    def test_poll_skips_owned_session(self):
        with self.engine.exclusive_session() as acquired:
            self.assertTrue(acquired)
            self.assertEqual(self.engine.poll().status, 'skipped')
            self.assertFalse(self.hp.requests)
        self.assertEqual(self.engine.poll().status, 'success')

    def test_non_reentrant_and_no_foreign_release(self):
        with self.engine.exclusive_session() as acquired:
            self.assertTrue(acquired)
            with self.engine.exclusive_session() as nested:
                self.assertFalse(nested)
            self.assertEqual(self.engine.poll().status, 'skipped')
        self.assertEqual(self.engine.poll().status, 'success')

    def test_exception_releases(self):
        with self.assertRaises(RuntimeError):
            with self.engine.exclusive_session() as acquired:
                self.assertTrue(acquired)
                raise RuntimeError('fixture failure')
        self.assertEqual(self.engine.poll().status, 'success')

    def test_poll_blocks_second_owner(self):
        started, release = threading.Event(), threading.Event()
        self.hp.gate = (started, release)
        with ThreadPoolExecutor(max_workers=1) as pool:
            future = pool.submit(self.engine.poll)
            try:
                self.assertTrue(started.wait(5))
                with self.engine.exclusive_session() as acquired:
                    self.assertFalse(acquired)
                self.assertEqual(self.engine.poll().status, 'skipped')
            finally:
                release.set()
            self.assertEqual(future.result(timeout=5).status, 'success')

    def test_transaction_owns_all_three_exchanges(self):
        wire = FixtureWire([frame(), frame('20.5'), frame('20.5')])
        sim = ProtocolSimulation(wire, approved={('SP', 69)}, limits={('SP', 69): (18, 22)})
        original = wire.exchange
        observed = []
        def exchange(*args):
            observed.append(self.engine.poll().status)
            with self.engine.exclusive_session() as acquired:
                self.assertFalse(acquired)
            return original(*args)
        wire.exchange = exchange
        with self.engine.exclusive_session() as acquired:
            self.assertTrue(acquired)
            self.assertEqual(sim.execute(69, 20.5).outcome, Outcome.CONFIRMED)
        self.assertEqual(observed, ['skipped'] * 3)
        self.assertFalse(self.hp.requests)
        self.assertEqual(self.engine.poll().status, 'success')

    def test_uncertain_releases_but_simulation_stays_blocked(self):
        wire = FixtureWire([frame()], short_at=2)
        sim = ProtocolSimulation(wire, approved={('SP', 69)}, limits={('SP', 69): (18, 22)})
        with self.engine.exclusive_session() as acquired:
            self.assertTrue(acquired)
            self.assertEqual(sim.execute(69, 20.5).outcome, Outcome.UNCERTAIN)
        self.assertEqual(self.engine.poll().status, 'success')
        with self.engine.exclusive_session() as acquired:
            self.assertTrue(acquired)
            self.assertEqual(sim.execute(69, 21).outcome, Outcome.REJECTED)
        self.assertEqual(len(wire.events), 2)

    def test_two_workers_cannot_own_same_session(self):
        started, release = threading.Event(), threading.Event()
        def hold():
            with self.engine.exclusive_session() as acquired:
                self.assertTrue(acquired)
                started.set()
                self.assertTrue(release.wait(5))
        def attempt():
            with self.engine.exclusive_session() as acquired:
                return acquired
        with ThreadPoolExecutor(max_workers=2) as pool:
            future = pool.submit(hold)
            try:
                self.assertTrue(started.wait(5))
                self.assertFalse(pool.submit(attempt).result(timeout=5))
            finally:
                release.set()
            future.result(timeout=5)
            self.assertTrue(pool.submit(attempt).result(timeout=5))

    def test_poll_failure_releases(self):
        self.engine._factory = lambda timeout: (_ for _ in ()).throw(IOError('fixture'))
        self.assertEqual(self.engine.poll().status, 'failed')
        with self.engine.exclusive_session() as acquired:
            self.assertTrue(acquired)


if __name__ == '__main__':
    unittest.main(verbosity=2)
