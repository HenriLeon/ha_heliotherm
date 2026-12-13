"""Offline lifecycle tests using minimal HA stubs and the actual polling engine."""
import asyncio
import sys
import threading
import types
import unittest
from datetime import datetime

from test_native_polling import FakeHeatpump, NativePollingEngine, PollSettings, load_catalogue


def stub(name, **attrs):
    module = types.ModuleType(name)
    module.__dict__.update(attrs)
    sys.modules[name] = module


stub('homeassistant')
stub('homeassistant.core', HomeAssistant=object, callback=lambda fn: fn)
stub('homeassistant.helpers')
stub('homeassistant.helpers.event', async_track_time_interval=lambda *args: lambda: None)
stub('_heliotherm_polling_test.native_client', NativeTcpHeatpump=object)
from _heliotherm_polling_test.native_hub import HaHeliothermNativeHub, convert_legacy_values


class FakeHass:
    async def async_add_executor_job(self, fn, *args):
        return await asyncio.to_thread(fn, *args)


class HubTests(unittest.IsolatedAsyncioTestCase):
    def make_hub(self, **kwargs):
        hp = FakeHeatpump(load_catalogue(), **kwargs)
        engine = NativePollingEngine(lambda timeout: hp, PollSettings(delay_ms=0))
        return HaHeliothermNativeHub(FakeHass(), 'test', engine), hp

    def test_conversion(self):
        self.assertEqual(convert_legacy_values({'temp_aussen': '-2.5', 'on_off_verdichter': '1',
            'ww_vorrang': '0', 'verdichteranforderung': '1', 'bar_hochdruck': 'NaN',
            'on_off_stoerung': '2', 'temp_vorlauf': 'broken'}),
            {'temp_aussen': -2.5, 'on_off_verdichter': 'on', 'ww_vorrang': 'off', 'verdichteranforderung': True})

    async def test_success_and_diagnostics(self):
        hub, hp = self.make_hub()
        notifications = []
        hub.async_add_haheliotherm_modbus_sensor(lambda: notifications.append(True))
        self.assertTrue(await hub.async_refresh_modbus_data())
        self.assertEqual(len(hub.data), 20)
        self.assertEqual(hub.diagnostics['poll_successes'], 1)
        self.assertIsInstance(hub.diagnostics['poll_last_success'], datetime)
        self.assertEqual(len(notifications), 1)
        await hub.async_shutdown()
        self.assertFalse(await hub.async_refresh_modbus_data())

    async def test_partial_failure_recovery(self):
        hub, hp = self.make_hub(invalid=('MP', 0))
        self.assertTrue(await hub.async_refresh_modbus_data())
        self.assertNotIn('temp_aussen', hub.data)
        self.assertEqual(hub.diagnostics['poll_partials'], 1)
        hp.mismatch = ('MP', 3)
        self.assertFalse(await hub.async_refresh_modbus_data())
        self.assertFalse(hub.data)
        self.assertEqual(hub.diagnostics['poll_failures'], 1)
        hp.mismatch = hp.invalid = None
        self.assertTrue(await hub.async_refresh_modbus_data())
        self.assertEqual(hub.diagnostics['poll_successes'], 1)
        await hub.async_shutdown()

    async def test_cancelled_caller_shutdown_waits_for_worker(self):
        entered, release = threading.Event(), threading.Event()
        hub, hp = self.make_hub(gate=(entered, release))
        caller = asyncio.create_task(hub.async_refresh_modbus_data())
        try:
            self.assertTrue(await asyncio.to_thread(entered.wait, 2))
            caller.cancel()
            with self.assertRaises(asyncio.CancelledError):
                await caller
            self.assertFalse(await hub.async_refresh_modbus_data())
            self.assertEqual(hub.diagnostics['poll_skipped'], 1)
            shutdown = asyncio.create_task(hub.async_shutdown())
            await asyncio.sleep(0)
            self.assertFalse(shutdown.done())
            self.assertFalse(await hub.async_refresh_modbus_data())
        finally:
            release.set()
            await hub.async_shutdown()
        await shutdown
        self.assertTrue(hp.closed)
        self.assertEqual(len(hp.requests), 20)


if __name__ == '__main__':
    unittest.main(verbosity=2)
