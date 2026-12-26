"""Full public catalogue against simulated serial responses only."""
import unittest
from test_native_hub import HubTests as _Tests
from test_native_polling import FakeHeatpump


class SweepTests(unittest.IsolatedAsyncioTestCase):
    def make(self):
        hub, _ = _Tests().make_hub()
        hub.enable_background()
        bg = hub.background
        hp = FakeHeatpump(bg.points)
        bg.engine._factory = lambda timeout: hp
        hub.async_add_parameter_sensors(tuple(p.key for p in hub.extra_parameters[:160]), lambda: None)
        return hub, bg, hp

    async def test_complete(self):
        hub, bg, hp = self.make()
        for _ in range(5):
            self.assertTrue(await hub.async_refresh_modbus_data())
        self.assertEqual(bg.stats['sweeps'], 1)
        self.assertEqual(bg.stats['complete_sweeps'], 1)
        self.assertEqual(bg.diagnostics()['fresh'], 395)
        self.assertEqual(bg.stats['received'], 395)
        self.assertEqual(hub.diagnostics['poll_received'], 180)
        self.assertEqual(len(set(hp.requests)), 575)
        self.assertNotIn('SP,NR=415', hp.requests)
        self.assertTrue(all(r.split(',')[0] in ('SP','MP') and r.split(',NR=')[1].isdigit()
                            for r in hp.requests))
        self.assertEqual(set(bg.values).intersection(hub.data), set())
        code=bg.plan[0]
        bg.stamps[code] -= 10000
        self.assertFalse(bg.fresh(code))
        hp.invalid = bg.points[code].address
        await hub.async_refresh_modbus_data()
        self.assertNotIn(code, bg.values)
        self.assertEqual(bg.stats['partial_batches'], 1)
        self.assertEqual(hub.diagnostics['poll_status'], 'success')
        await hub.async_shutdown()

    async def test_failure_isolation(self):
        hub, bg, hp = self.make()
        hp.wrong_id = ('SP', 463)
        for _ in range(5):
            await hub.async_refresh_modbus_data()
        self.assertEqual(bg.stats['failed_batches'], 1)
        self.assertEqual(hub.diagnostics['poll_successes'], 5)
        self.assertEqual(hub.diagnostics['poll_failures'], 0)
        self.assertNotIn('SP463', bg.values)
        await hub.async_shutdown()

    async def test_customer_priority_and_load(self):
        hub, bg, hp = self.make()
        await bg.refresh(hub._hass, set(), 50)
        self.assertEqual(bg.stats['deferred'], 1)
        ticket = bg.engine.begin_customer_wait()
        try:
            await bg.refresh(hub._hass, set(), 4)
        finally:
            bg.engine.end_customer_wait(ticket)
        self.assertEqual(bg.stats['deferred'], 2)
        self.assertFalse(hp.requests)
        await hub.async_shutdown()


if __name__ == '__main__':
    unittest.main(defaultTest='SweepTests')
