"""Offline Modbus regression checks; no HA, pymodbus or network required.

Executes selected actual source definitions with minimal explicit stubs.
Baseline fingerprints derive from original commit 1d458a4.
"""
import ast
import asyncio
import hashlib
import logging
import threading
import types
import unittest
from datetime import timedelta
from pathlib import Path
from typing import Optional

ROOT = Path(__file__).resolve().parents[1] / 'custom_components' / 'ha_heliotherm'


def tree(name):
    return ast.parse((ROOT / name).read_text(encoding='utf-8'))


def fingerprint(node):
    return hashlib.sha256(ast.dump(node, include_attributes=False).encode()).hexdigest()


def definitions(name, *names):
    return [n for n in tree(name).body if getattr(n, 'name', None) in names]


def execute(nodes, namespace):
    code = ast.Module(body=[ast.ImportFrom(module='__future__', names=[ast.alias(name='annotations')], level=0), *nodes], type_ignores=[])
    exec(compile(ast.fix_missing_locations(code), '<integration source>', 'exec'), namespace)


class FakeClient:
    DATATYPE = types.SimpleNamespace(UINT32='uint32')

    def __init__(self, **kwargs):
        self.settings = kwargs
        self.calls = []
        self.input = [(-25) & 65535, 505, 414, 363, 356, 79, 39, 82, (-10) & 65535, 413, 668, 68, 242, 1, 0, 1, 0, 0, 260, 200, 42, (-500) & 65535, 0, 82, 402, 386, 0, 1, 0, 0, 10, 20]
        self.counters = [505352, 111339, 81766, 25217, 136560, 2170, 587120, (-92) & 0xffffffff]
        self.holding = [0] * 27
        for i, v in {0: 1, 1: 200, 2: 402, 4: 180, 5: 500, 6: 400, 7: 3, 12: 0}.items():
            self.holding[i] = v

    def read_input_registers(self, address, *, count, device_id):
        self.calls.append(('input', address, count, device_id))
        values = self.input if address == 10 else [word for x in self.counters for word in (x >> 16, x & 65535)]
        return types.SimpleNamespace(registers=values)

    def read_holding_registers(self, *, address, count, device_id):
        self.calls.append(('holding', address, count, device_id))
        return types.SimpleNamespace(registers=self.holding)

    def convert_from_registers(self, registers, *, data_type):
        assert data_type == 'uint32'
        return [(a << 16) | b for a, b in zip(registers[::2], registers[1::2])]

    def write_register(self, *, address, value, device_id):
        self.calls.append(('write', address, value, device_id))


class ModbusTests(unittest.IsolatedAsyncioTestCase):
    def namespace(self):
        ns = dict(asyncio=asyncio, timedelta=timedelta, threading=threading,
                  Optional=Optional, callback=lambda fn: fn, ModbusTcpClient=FakeClient,
                  CONF_HOST='host', CONF_NAME='name', CONF_PORT='port', CONF_PROTOCOL='protocol',
                  DEFAULT_PROTOCOL='modbus', PROTOCOL_NATIVE='native_tcp', DOMAIN='ha_heliotherm',
                  DEFAULT_SCAN_INTERVAL=15, PLATFORMS=['select', 'sensor', 'binary_sensor', 'climate'],
                  NATIVE_PLATFORMS=['sensor', 'binary_sensor', 'number'], _LOGGER=logging.getLogger(__name__))
        execute(definitions('__init__.py', 'HaHeliothermModbusHub', 'get_platforms', 'async_setup_entry', 'async_unload_entry'), ns)
        return ns

    def hub(self):
        return self.namespace()['HaHeliothermModbusHub'](None, 'test', 'offline', 502, 15)

    def test_baseline_fingerprints(self):
        # AST comparison ignores whitespace and comments, but detects code changes.
        for name, expected in BASELINE.items():
            node = definitions('__init__.py', 'HaHeliothermModbusHub')[0] if name == 'hub' else tree(name)
            if name == 'number.py':
                setup = next(n for n in node.body if getattr(n, 'name', None) == 'async_setup_entry')
                branches = [n for n in setup.body if isinstance(n, ast.If)]
                self.assertEqual(len(branches), 1)
                self.assertEqual(ast.unparse(branches[0].test), "getattr(hub, 'is_native', False)")
                setup.body.remove(branches[0])
            if name == 'const.py':
                node = ast.Module(body=node.body[:CONST_LENGTH], type_ignores=[])
            self.assertEqual(fingerprint(node), expected, name)

    def test_read_registers_and_scaling(self):
        hub = self.hub()
        self.assertTrue(hub.read_modbus_registers())
        self.assertEqual(hub._client.calls, [('input',10,32,1), ('input',60,16,1), ('holding',100,27,1)])
        expected = dict(temp_aussen=-2.5, temp_brauchwasser=50.5, temp_vorlauf=41.4,
                        temp_ruecklauf=36.3, temp_verdampfung=-1.0, temp_frischwasser=None,
                        bar_niederdruck=6.8, bar_hochdruck=24.2, on_off_verdichter='on',
                        on_off_pufferladepumpe='off', on_off_evu_sperre='on',
                        verdichteranforderung='Heizen', n_soll_verdichter=200,
                        wmz_heizung=505352, stromz_gesamt=136560, wmz_leistung=-9.2,
                        select_betriebsart='Auto', select_mkr1_betriebsart='Sommer',
                        climate_hkr_raum_soll={'temperature':20.0},
                        climate_ww_bereitung={'target_temp_low':40.0,'target_temp_high':50.0,'temperature':50.5})
        for key, value in expected.items():
            self.assertEqual(hub.data[key], value, key)

    async def test_writes(self):
        hub = self.hub()
        await hub.set_betriebsart('Auto')
        await hub.set_mkr1_betriebsart('Sommer')
        await hub.set_mkr2_betriebsart('Aus')
        await hub.set_raumtemperatur(20.5)
        await hub.set_rltkuehlen(18)
        await hub.set_ww_bereitung(40, 50)
        await hub.set_rl_soll(40.2)
        await hub.set_betriebsart('unknown')
        self.assertEqual(hub._client.calls, [('write', a,v,1) for a,v in [(100,1),(107,3),(112,0),(101,205),(104,180),(105,500),(106,400),(102,402),(103,1)]])

    def test_modes(self):
        hub = self.hub()
        for code in range(8):
            self.assertEqual(hub.getbetriebsartnr(hub.getbetriebsart(code)), code)
        self.assertIsNone(hub.getbetriebsart(8))

    async def test_legacy_and_explicit_modbus_setup_unload(self):
        for protocol in ({}, {'protocol':'modbus'}):
            ns = self.namespace()
            calls = []
            async def forward(entry, platforms):
                calls.append(('setup', list(platforms)))
            async def unload(entry, platforms):
                calls.append(('unload', list(platforms)))
                return True
            hass = types.SimpleNamespace(data={}, config_entries=types.SimpleNamespace(async_forward_entry_setups=forward, async_unload_platforms=unload))
            entry = types.SimpleNamespace(data=dict(name='test', host='offline', port='502', **protocol))
            self.assertTrue(await ns['async_setup_entry'](hass, entry))
            hub = hass.data['ha_heliotherm']['test']['hub']
            self.assertIsInstance(hub, ns['HaHeliothermModbusHub'])
            self.assertEqual(hub._client.settings['port'], 502)
            self.assertEqual(hub._scan_interval.total_seconds(), 15)
            self.assertTrue(await ns['async_unload_entry'](hass, entry))
            self.assertEqual(hass.data['ha_heliotherm'], {})
            self.assertEqual(calls, [('setup',ns['PLATFORMS']),('unload',ns['PLATFORMS'])])

    def test_native_platform_isolation(self):
        ns = self.namespace()
        self.assertEqual(ns['get_platforms'](types.SimpleNamespace(data={'protocol':'native_tcp'})), ['sensor','binary_sensor','number'])


BASELINE = {'const.py': 'cd98d0d03a2f141e7954dc1e993cbf367fd36948d69d4fdbc422ba52d5587b0f', 'climate.py': 'c0d159d51eeba688fceb1b22f567ab5afcbf345c3622b2fd7e0a23467c8a04bb', 'number.py': '4a31f908dfb943208946da0cd575105e93c2bf839b25422f6331c272c02f6fa2', 'select.py': '58f894a3d6007e25501a27708d858f125ef76df06f0ea5297e57abb0f8dc48c2', 'hub': 'a18d846cfca7242c354e343c2dd023c49b3011e120b7f0a38ce1f1d8e1720f39'}
CONST_LENGTH = 23

if __name__ == "__main__":
    unittest.main(verbosity=2)
