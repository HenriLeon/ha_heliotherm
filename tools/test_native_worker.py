import asyncio
import threading
import unittest
from unittest.mock import patch
from test_native_session_lock import NativePollingEngine, PollSettings, FakeHeatpump, load_catalogue
from test_native_protocol import frame
from simulate_native_protocol import FixtureWire, ProtocolSimulation, Outcome
from simulate_native_worker import OfflineWorker, BusyError


class WorkerTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.engine = NativePollingEngine(lambda timeout: FakeHeatpump(load_catalogue()), PollSettings(delay_ms=0))
        self.wire = FixtureWire([frame(), frame('20.5'), frame('20.5')])
        self.sim = ProtocolSimulation(self.wire, approved={('SP',69)}, limits={('SP',69):(18,22)})
        self.worker = OfflineWorker(self.engine, self.sim)

    async def gate(self):
        started, release = threading.Event(), threading.Event()
        original = self.wire.exchange
        def exchange(*args):
            started.set()
            if not release.wait(5):
                raise TimeoutError('fixture gate')
            return original(*args)
        self.wire.exchange = exchange
        self.addCleanup(release.set)
        task = asyncio.create_task(self.worker.execute(69,20.5))
        if not await asyncio.to_thread(started.wait, 2):
            release.set()
            await task
            self.fail('worker did not start')
        return task, release

    async def test_success(self):
        self.assertEqual((await self.worker.execute(69,20.5)).outcome, Outcome.CONFIRMED)
        self.assertEqual(self.worker.last_result.outcome, Outcome.CONFIRMED)

    async def test_already_completed_executor_future(self):
        loop = asyncio.get_running_loop()
        def immediate(executor, fn, *args):
            future = loop.create_future()
            future.set_result(fn(*args))
            return future
        with patch.object(loop, 'run_in_executor', side_effect=immediate):
            result = await self.worker.execute(69, 20.5)
        self.assertEqual(result.outcome, Outcome.CONFIRMED)
        self.assertIs(self.worker.last_result, result)
        self.assertIsNone(self.worker.active)

    async def test_cancel_keeps_lock(self):
        task, release = await self.gate()
        try:
            task.cancel()
            with self.assertRaises(asyncio.CancelledError):
                await task
            self.assertEqual(self.engine.poll().status,'skipped')
            with self.assertRaises(BusyError):
                await self.worker.execute(69,21)
        finally:
            release.set()
            await self.worker.shutdown()
        self.assertEqual(self.worker.last_result.outcome, Outcome.CONFIRMED)
        self.assertEqual(self.engine.poll().status,'success')

    async def test_shutdown_waits(self):
        task, release = await self.gate()
        stop = asyncio.create_task(self.worker.shutdown())
        try:
            await asyncio.sleep(0)
            self.assertFalse(stop.done())
            with self.assertRaises(BusyError):
                await self.worker.execute(69,21)
        finally:
            release.set()
            await task
            await stop
        self.assertTrue(self.worker.closed)

    async def test_cancelled_shutdown_can_be_rejoined(self):
        task, release = await self.gate()
        stop = asyncio.create_task(self.worker.shutdown())
        try:
            await asyncio.sleep(0)
            stop.cancel()
            with self.assertRaises(asyncio.CancelledError):
                await stop
            self.assertEqual(self.engine.poll().status,'skipped')
            self.assertTrue(self.worker.closed)
        finally:
            release.set()
            await self.worker.shutdown()
            await task

    async def test_busy_engine(self):
        with self.engine.exclusive_session():
            with self.assertRaises(BusyError):
                await self.worker.execute(69,20.5)
        self.assertEqual(self.wire.events, [])

    async def test_expired_before_start(self):
        with patch('simulate_native_worker.monotonic', side_effect=[0,10]):
            with self.assertRaises(TimeoutError):
                await self.worker.execute(69,20.5)
        self.assertEqual(self.wire.events, [])
        self.assertEqual(self.engine.poll().status,'success')

    async def test_uncertain_survives_cancellation(self):
        self.wire.short_at = 2
        task, release = await self.gate()
        try:
            task.cancel()
            with self.assertRaises(asyncio.CancelledError):
                await task
        finally:
            release.set()
            await self.worker.shutdown()
        self.assertEqual(self.worker.last_result.outcome,Outcome.UNCERTAIN)
        self.assertTrue(self.sim.blocked)
        self.assertEqual(len(self.wire.events),2)

    async def test_closed_rejects(self):
        await self.worker.shutdown()
        with self.assertRaises(BusyError):
            await self.worker.execute(69,20.5)
        self.assertEqual(self.wire.events,[])

if __name__ == '__main__':
    unittest.main(verbosity=2)
