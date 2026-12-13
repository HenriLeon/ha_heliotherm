import asyncio
import sqlite3
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch
from test_native_session_lock import NativePollingEngine, PollSettings, FakeHeatpump, load_catalogue
from test_native_protocol import frame
from simulate_native_protocol import FixtureWire, ProtocolSimulation, Outcome
from simulate_native_journal import Journal, JournalBlocked
from simulate_native_worker import BusyError
from simulate_native_service import OfflineNativeService


class ServiceTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.j = Journal.initialize(Path(tmp.name)/'state.sqlite')
        self.engine = NativePollingEngine(lambda timeout: FakeHeatpump(load_catalogue()), PollSettings(delay_ms=0))

    def service(self, chunks=(), *, approved=True, journal=None):
        wire = FixtureWire.bounded(chunks)
        sim = ProtocolSimulation(wire, approved={('SP',69)} if approved else (), limits={('SP',69):(18,22)})
        return OfflineNativeService(self.engine, journal or self.j, sim), wire

    async def test_confirmed_and_diagnostics(self):
        svc, wire = self.service([frame()[:4],frame()[4:],frame('20.5'),frame('20.5')])
        result = await svc.execute(69,20.5)
        self.assertEqual(result.outcome, Outcome.CONFIRMED)
        self.assertIs(svc.last_result,result)
        self.assertEqual(len(wire.events),3)
        self.assertEqual(svc.diagnostics().confirmed,1)
        self.assertFalse(svc.diagnostics().write_authorized)
        self.assertEqual(self.j.state()[3],'clear')

    async def test_default_deny(self):
        svc,wire=self.service(approved=False)
        self.assertEqual((await svc.execute(69,20.5)).outcome,Outcome.REJECTED)
        self.assertFalse(wire.events)
        self.assertEqual(svc.diagnostics().rejected,1)

    async def test_busy_no_reservation(self):
        svc,wire=self.service()
        with self.engine.exclusive_session():
            with self.assertRaises(BusyError): await svc.execute(69,20.5)
        self.assertEqual(svc.diagnostics().reserved,0)
        self.assertFalse(wire.events)

    async def test_uncertain_quarantine_restart(self):
        svc,wire=self.service([frame(),b''])
        self.assertEqual((await svc.execute(69,20.5)).outcome,Outcome.UNCERTAIN)
        self.assertTrue(wire._bounded.quarantined)
        new,newwire=self.service(journal=Journal(self.j.path))
        with self.assertRaises(JournalBlocked): await new.execute(69,21)
        self.assertFalse(newwire.events)
        self.assertTrue(new.diagnostics().reconciliation_required)

    async def test_reconcile_read_only(self):
        svc,wire=self.service([frame(),b''])
        await svc.execute(69,20.5)
        token=self.j.state()[0]
        fresh=FixtureWire.bounded([frame('20.5')])
        svc.reconcile_fixture(token,fresh,acknowledged=True,expected_observed=20.5)
        self.assertEqual(fresh.events,['SP,NR=69'])
        self.assertEqual(svc.diagnostics().uncertain,1)
        self.assertEqual(svc.diagnostics().reconciled,1)
        self.assertFalse(svc.diagnostics().reconciliation_required)
        new,_=self.service([frame('20.5')])
        self.assertEqual((await new.execute(69,20.5)).outcome,Outcome.UNCHANGED)

    async def test_missing_storage(self):
        svc,wire=self.service(journal=Journal(self.j.path.parent/'missing.sqlite'))
        with self.assertRaises(sqlite3.Error): await svc.execute(69,20.5)
        self.assertFalse(wire.events)
        self.assertIsNone(svc.diagnostics().reserved)

    async def test_missing_trigger(self):
        with self.j._transaction() as db: db.execute('DROP TRIGGER audit_no_update')
        svc,wire=self.service()
        with self.assertRaises(JournalBlocked): await svc.execute(69,20.5)
        self.assertFalse(wire.events)

    async def test_finish_failure(self):
        svc,wire=self.service([frame(),frame('20.5'),frame('20.5')])
        with patch.object(self.j,'_finish',side_effect=OSError('fixture failure')):
            with self.assertRaises(OSError): await svc.execute(69,20.5)
        self.assertEqual(self.j.state()[3],'pending')
        self.assertEqual(self.engine.poll().status,'success')
        self.assertIsNone(svc.last_result)

    async def test_cancel_keeps_lock_and_persists(self):
        svc,wire=self.service([frame(),frame('20.5'),frame('20.5')])
        started,release=threading.Event(),threading.Event()
        original=wire.exchange
        def gate(*args):
            started.set()
            if not release.wait(5): raise TimeoutError('fixture gate')
            return original(*args)
        wire.exchange=gate
        task=asyncio.create_task(svc.execute(69,20.5))
        try:
            self.assertTrue(await asyncio.to_thread(started.wait,2))
            task.cancel()
            with self.assertRaises(asyncio.CancelledError): await task
            self.assertEqual(self.engine.poll().status,'skipped')
            with self.assertRaises(BusyError): svc.reconcile_fixture('x',FixtureWire.bounded([]))
        finally:
            release.set()
            await svc.shutdown()
        self.assertEqual(svc.last_result.outcome,Outcome.CONFIRMED)
        self.assertEqual(svc.diagnostics().confirmed,1)

    async def test_single_use_and_transport_guard(self):
        svc,wire=self.service([frame()])
        await svc.execute(69,20)
        with self.assertRaises(BusyError): await svc.execute(69,20)
        self.assertEqual(len(wire.events),1)
        with self.assertRaises(TypeError): OfflineNativeService(self.engine,self.j,ProtocolSimulation(FixtureWire([])))

if __name__=='__main__': unittest.main(verbosity=2)
