"""Offline Sprint 10B regression tests."""
import asyncio
import json
import unittest
from unittest.mock import patch
from types import SimpleNamespace
import test_native_hub


class ContinuityTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.hub, self.hp = test_native_hub.HubTests().make_hub()
        self.d = self.hub.diagnostics

    async def test_complete_partial_recovery(self):
        with patch('_heliotherm_polling_test.native_hub.monotonic', side_effect=[10, 102.5]):
            await self.hub.async_refresh_modbus_data()
            first = self.d['poll_last_complete']
            self.assertTrue(first)
            self.assertIsNone(self.d['poll_max_complete_gap'])
            self.hp.overrides[('MP', 56)] = 'invalid'
            for _ in range(2):
                await self.hub.async_refresh_modbus_data()
            self.assertEqual(self.d['poll_incomplete_streak'], 2)
            self.assertEqual(first, self.d['poll_last_complete'])
            self.hp.overrides[('MP', 56)] = '0'
            await self.hub.async_refresh_modbus_data()
        self.assertEqual(self.d['poll_max_complete_gap'], 92.5)
        self.assertEqual(self.d['poll_incomplete_streak'], 0)
        self.assertEqual(self.d['poll_max_incomplete_streak'], 2)
        json.dumps({k:v for k,v in self.d.items() if k != 'poll_last_success'})

    async def test_skip_attribution(self):
        self.hub._active_task = asyncio.get_running_loop().create_future()
        await self.hub.async_refresh_modbus_data()
        self.hub._active_task.cancel()
        with patch.object(self.hub._engine, 'poll', return_value=SimpleNamespace(status='skipped')):
            await self.hub.async_refresh_modbus_data()
        self.assertEqual([self.d[k] for k in ('poll_skipped','poll_engine_skips','poll_overlap_skips')], [2,1,1])
        self.assertEqual(self.d['poll_incomplete_streak'], 0)

    async def test_adapter_exception(self):
        with patch.object(self.hub._engine, 'poll', side_effect=RuntimeError), self.assertLogs(level='ERROR'):
            await self.hub.async_refresh_modbus_data()
        self.assertEqual(self.d['poll_incomplete_streak'], 1)
        self.assertIsNone(self.d['poll_last_complete'])
        self.assertIsNone(self.d['poll_max_complete_gap'])


if __name__ == '__main__':
    unittest.main()
