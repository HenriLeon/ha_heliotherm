"""Offline lifecycle tests using minimal HA stubs and the actual polling engine."""
import asyncio
import sys
import threading
import types
import unittest
from unittest.mock import Mock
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
            {'temp_aussen': -2.5, 'on_off_verdichter': 'on', 'ww_vorrang': 'off', 'verdichteranforderung': 1})

    async def test_compressor_demand_codes(self):
        hub, hp = self.make_hub()
        for code in range(6):
            hp.overrides[('MP', 56)] = str(code)
            self.assertTrue(await hub.async_refresh_modbus_data())
            self.assertEqual(hub.diagnostics['poll_status'], 'success')
            self.assertIs(type(hub.data['verdichteranforderung']), int)
            self.assertEqual(hub.data['verdichteranforderung'], code)
        hp.overrides[('MP', 56)] = '6'
        await hub.async_refresh_modbus_data()
        self.assertEqual(hub.data['verdichteranforderung'], 6)
        hp.overrides[('MP', 56)] = 'invalid'
        await hub.async_refresh_modbus_data()
        self.assertEqual(hub.diagnostics['poll_status'], 'partial')
        self.assertEqual(hub.diagnostics['conversion_failure_addresses'], ['MP 56'])
        self.assertEqual(hub.diagnostics['unsupported_addresses'], [])
        hp.overrides[('MP', 56)] = '2'
        await hub.async_refresh_modbus_data()
        self.assertEqual(hub.diagnostics['conversion_failure_addresses'], [])
        self.assertEqual(hub.diagnostics['poll_status'], 'success')
        await hub.async_shutdown()

    async def test_enum_descriptions_and_integer_counters(self):
        hub, hp = self.make_hub()
        index = hub.parameter_index
        self.assertEqual(index['verdichteranforderung'].describe(2), 'Heating')
        self.assertEqual(index['verdichteranforderung'].describe(2, 'de'), 'Heizen')
        self.assertEqual(index['verdichteranforderung'].describe(5), 'AH_ZP')
        self.assertEqual(index['verdichteranforderung'].describe(6), 'Unknown (6)')
        self.assertIsNone(index['verdichteranforderung'].describe(None))
        hp.overrides[('SP', 13)] = '1'
        hp.overrides[('MP', 41)] = '1548'
        for key in ('sp_013', 'mp_041'):
            hub.async_add_parameter_sensor(key, lambda: None)
        hub.async_add_parameter_sensor('sp_013', lambda: None)
        await hub.async_refresh_modbus_data()
        self.assertEqual(hub.diagnostics['poll_requested'], 22)
        self.assertIs(type(hub.data['mp_041']), int)
        self.assertIs(type(hub.data['sp_013']), int)
        self.assertEqual(index['sp_013'].describe(hub.data['sp_013']), 'Automatic')
        hp.overrides[('SP', 13)] = '12'
        await hub.async_refresh_modbus_data()
        self.assertEqual(index['sp_013'].describe(hub.data['sp_013']), 'Unknown (12)')
        await hub.async_shutdown()

    def install_sensor_stubs(self):
        # Import the actual sensor classes with minimal HA stubs, not a live HA instance.
        stub('homeassistant.const', CONF_NAME='name', EntityCategory=types.SimpleNamespace(DIAGNOSTIC='diagnostic'))
        stub('homeassistant.components')
        classes = types.SimpleNamespace(**{k: k for k in ('TEMPERATURE', 'PRESSURE', 'ENERGY', 'POWER', 'VOLTAGE', 'CURRENT', 'FREQUENCY', 'TIMESTAMP')})
        class FakeSensor:
            def async_write_ha_state(self):
                pass
        stub('homeassistant.components.sensor', SensorEntity=FakeSensor, SensorDeviceClass=classes, SensorStateClass=types.SimpleNamespace(TOTAL_INCREASING="total_increasing", MEASUREMENT="measurement"))
        stub('homeassistant.components.input_number')
        stub('homeassistant.util')
        stub('homeassistant.util.dt')
        stub('_heliotherm_polling_test.const', ATTR_MANUFACTURER='Heliotherm', DOMAIN='ha_heliotherm', SENSOR_TYPES={}, HaHeliothermSensorEntityDescription=object)

    async def test_gateway_outage_and_fresh_session_recovery(self):
        self.install_sensor_stubs()
        from _heliotherm_polling_test.sensor import NativeCatalogueSensor, NativeCalculatedSensor
        from _heliotherm_polling_test.native_efficiency import CALCULATIONS

        index = load_catalogue()
        healthy, dropped, refused, timeout, recovered = sessions = [
            FakeHeatpump(index) for _ in range(5)]
        factory = Mock(side_effect=sessions)
        engine = NativePollingEngine(factory, PollSettings(delay_ms=0))
        hub = HaHeliothermNativeHub(FakeHass(), 'test', engine)
        self.addAsyncCleanup(hub.async_shutdown)
        power = NativeCatalogueSensor('test', hub, {}, index['mp_083'])
        cop = NativeCalculatedSensor('test', hub, {}, CALCULATIONS[0])
        await power.async_added_to_hass()
        await cop.async_added_to_hass()
        events = []
        hub.async_add_haheliotherm_modbus_sensor(
            lambda: events.append((power.available, cop.available)))
        healthy.overrides.update({('MP', 83): '2000', ('MP', 89): '8'})
        recovered.overrides.update({('MP', 83): '3000', ('MP', 89): '9'})
        # Drop the connection after a valid prefix, with a delayed reply still queued.
        original = dropped.read_response
        def delayed_stream():
            yield original()
            yield ConnectionResetError('simulated disconnect')
            yield original()
        dropped.read_response = Mock(side_effect=delayed_stream())
        refused.open_connection = Mock(side_effect=ConnectionRefusedError())
        timeout.login = Mock(side_effect=TimeoutError())

        self.assertTrue(await hub.async_refresh_modbus_data())
        self.assertEqual((power.native_value, cop.native_value), (2000, 4))
        last_good = hub.diagnostics['poll_last_success']
        for streak, error in enumerate(('ConnectionResetError', 'ConnectionRefusedError',
                                        'TimeoutError'), 1):
            self.assertFalse(await hub.async_refresh_modbus_data())
            self.assertEqual(factory.call_count, streak + 1)
            self.assertEqual(hub.data, {})
            self.assertEqual(events[-1], (False, False))
            self.assertEqual(hub.diagnostics['poll_received'], 0)
            self.assertEqual(hub.diagnostics['poll_error_type'], error)
            self.assertEqual(hub.diagnostics['poll_last_success'], last_good)
            self.assertEqual(hub.diagnostics['poll_incomplete_streak'], streak)
        self.assertTrue(dropped.closed and timeout.closed)
        self.assertFalse(dropped.logged_out or timeout.logged_out)
        self.assertEqual(refused.requests + timeout.requests, [])
        self.assertTrue(await hub.async_refresh_modbus_data())
        self.assertEqual(dropped.read_response.call_count, 2)
        self.assertEqual((power.native_value, cop.native_value), (3000, 3))
        self.assertEqual(events, [(True, True)] + [(False, False)] * 3 + [(True, True)])
        self.assertEqual(hub.diagnostics['poll_incomplete_streak'], 0)
        self.assertEqual(hub.diagnostics['poll_max_incomplete_streak'], 3)
        self.assertIsNone(hub.diagnostics['poll_error_type'])
        self.assertTrue(recovered.logged_out and recovered.closed)
        await hub.async_shutdown()
        self.assertFalse(await hub.async_refresh_modbus_data())
        self.assertEqual(factory.call_count, 5)

    async def test_optional_description_sensors(self):
        self.install_sensor_stubs()
        from _heliotherm_polling_test.sensor import NativeCatalogueSensor, NativeDescriptionSensor
        hub, hp = self.make_hub()
        from _heliotherm_polling_test.sensor import NativePollingDiagnostic
        status = NativePollingDiagnostic("test", hub, {}, "poll_status", "Polling", None)
        for selected in ("en", "de", "en"):
            hub.parameter_language = selected
            self.assertEqual(status.extra_state_attributes["parameter_language"], selected)
            self.assertIn("unsupported_addresses", status.extra_state_attributes)
        index = hub.parameter_index
        cases = {4: (1, 'Ground-source system'), 6: (0, 'No fresh water station'),
                 10: (9, 'Running or pump-down'), 199: (2, 'Enabled (type 2)'),
                 222: (0, 'Not enabled'), 264: (0, 'Not configured'),
                 271: (0, 'Not configured'), 315: (1, 'Modulating compressor configured')}
        descriptions = []
        for number, (code, label) in cases.items():
            p = index[f'sp_{number:03}']
            self.assertEqual(p.describe(code), label)
            self.assertEqual(p.describe(99), 'Unknown (99)')
            self.assertIsNone(p.describe(None))
            self.assertNotEqual(p.describe(code, 'de'), label)
            entity = NativeDescriptionSensor('test', hub, {}, p)
            self.assertFalse(entity._attr_entity_registry_enabled_default)
            self.assertEqual(entity._attr_unique_id, f'test_sp_{number:03}_description')
            self.assertIn(f'(SP{number})', entity._attr_name)
            self.assertIsNone(entity._attr_native_unit_of_measurement)
            hp.overrides[('SP', number)] = str(code)
            numeric = NativeCatalogueSensor('test', hub, {}, p)
            await numeric.async_added_to_hass()
            await entity.async_added_to_hass()
            descriptions.append((entity, numeric, label))
        for key, label in [('sp_013', 'Operating mode description'), ('verdichteranforderung', 'Compressor demand')]:
            entity = NativeDescriptionSensor('test', hub, {}, index[key])
            self.assertTrue(entity._attr_entity_registry_enabled_default)
            p = index[key]
            self.assertEqual(entity._attr_name, f'test {p.label} description ({p.kind}{p.number})')
            hub.parameter_language = 'de'
            german = NativeDescriptionSensor('test', hub, {}, p)
            self.assertEqual(german._attr_unique_id, entity._attr_unique_id)
            if key == 'sp_013':
                self.assertEqual(german._attr_name, 'test Betriebsart – Beschreibung (SP13)')
                self.assertEqual(NativeCatalogueSensor('test',hub,{},p)._attr_name, 'test Betriebsart (SP13)')
            hub.parameter_language = 'en'
        await hub.async_refresh_modbus_data()
        self.assertEqual(hub.diagnostics['poll_requested'], 28)
        for entity, numeric, label in descriptions:
            self.assertTrue(entity.available)
            self.assertEqual(entity.native_value, label)
            self.assertEqual(entity.extra_state_attributes['code'], numeric.native_value)
            await entity.async_will_remove_from_hass()
        await hub.async_refresh_modbus_data()
        self.assertEqual(hub.diagnostics['poll_requested'], 28)
        for entity, numeric, label in descriptions:
            await numeric.async_will_remove_from_hass()
        await hub.async_refresh_modbus_data()
        self.assertEqual(hub.diagnostics['poll_requested'], 20)
        await hub.async_shutdown()

    async def test_applicability_lifecycle(self):
        await self.test_optional_description_sensors()
        from _heliotherm_polling_test.sensor import NativeCatalogueSensor
        hub, hp = self.make_hub()
        entity = NativeCatalogueSensor('test', hub, {}, hub.parameter_index['mp_069'])
        await entity.async_added_to_hass()
        await hub.async_refresh_modbus_data()
        self.assertEqual(hub.diagnostics['poll_requested'], 21)
        self.assertEqual(entity.extra_state_attributes['applicability'], 'unknown')
        config = NativeCatalogueSensor('test', hub, {}, hub.parameter_index['sp_222'])
        hp.overrides[('SP', 222)] = '0'
        await config.async_added_to_hass()
        await hub.async_refresh_modbus_data()
        self.assertEqual(hub.diagnostics['poll_requested'], 22)
        self.assertTrue(entity.available)
        self.assertEqual(entity.extra_state_attributes['applicability'], 'not_applicable')
        await config.async_will_remove_from_hass()
        await hub.async_refresh_modbus_data()
        self.assertEqual(entity.extra_state_attributes['applicability'], 'unknown')
        self.assertEqual(hub.diagnostics['poll_requested'], 21)
        await entity.async_will_remove_from_hass()
        await hub.async_shutdown()

    async def test_runtime_saturation(self):
        await self.test_optional_description_sensors()  # initialise existing HA stubs
        from _heliotherm_polling_test.sensor import NativeCatalogueSensor
        hub, hp = self.make_hub()
        entity = NativeCatalogueSensor('test', hub, {}, hub.parameter_index['sp_160'])
        self.assertEqual(entity._attr_native_unit_of_measurement, 's')
        await entity.async_added_to_hass()
        for value in (0, 999998, 999999, 1000000):
            hp.overrides[('SP', 160)] = str(value)
            await hub.async_refresh_modbus_data()
            self.assertEqual(entity.native_value, value)
            self.assertIs(type(entity.native_value), int)
            self.assertEqual(entity.extra_state_attributes['possible_saturation'], value == 999999)
            self.assertEqual(hub.diagnostics['poll_requested'], 21)
        hp.invalid = ('SP', 160)
        await hub.async_refresh_modbus_data()
        self.assertFalse(entity.available)
        self.assertIsNone(entity.extra_state_attributes['possible_saturation'])
        hp.invalid = None
        await hub.async_refresh_modbus_data()
        self.assertTrue(entity.available)
        await entity.async_will_remove_from_hass()
        await hub.async_shutdown()

    async def test_refined_catalogue_numeric_types(self):
        hub, hp = self.make_hub()
        cases = {9: 8481, 10: 9, 11: 639, 153: 1183, 155: 4824,
                 160: 999999, 199: 2, 222: 0, 315: 1}
        for number, value in cases.items():
            hp.overrides[("SP", number)] = str(value)
            hub.async_add_parameter_sensor(f"sp_{number:03}", lambda: None)
        await hub.async_refresh_modbus_data()
        self.assertEqual(hub.diagnostics['poll_status'], 'success')
        self.assertEqual(hub.diagnostics['poll_requested'], 20 + len(cases))
        for number, value in cases.items():
            actual = hub.data[f"sp_{number:03}"]
            self.assertIs(type(actual), int)
            self.assertEqual(actual, value)
        hp.overrides[("SP", 155)] = "1.5"
        await hub.async_refresh_modbus_data()
        self.assertEqual(hub.diagnostics['poll_status'], 'partial')
        self.assertEqual(hub.diagnostics['conversion_failure_addresses'], ['SP 155'])
        hp.overrides[("SP", 155)] = "4825"
        await hub.async_refresh_modbus_data()
        self.assertEqual(hub.diagnostics['poll_status'], 'success')
        await hub.async_shutdown()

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
        self.assertEqual(hub.diagnostics['unsupported_addresses'], ['MP 0'])
        self.assertEqual(hub.diagnostics['poll_partials'], 1)
        hp.mismatch = ('MP', 3)
        self.assertFalse(await hub.async_refresh_modbus_data())
        self.assertFalse(hub.data)
        self.assertEqual(hub.diagnostics['poll_failures'], 1)
        hp.mismatch = hp.invalid = None
        self.assertTrue(await hub.async_refresh_modbus_data())
        self.assertEqual(hub.diagnostics['poll_successes'], 1)
        await hub.async_shutdown()

    async def test_extra_subscription_lifecycle(self):
        hub, hp = self.make_hub()
        first = lambda: None
        second = lambda: None
        hub.async_add_parameter_sensor('temp_pufferspeicher', first)
        hub.async_add_parameter_sensor('temp_pufferspeicher', second)
        self.assertTrue(await hub.async_refresh_modbus_data())
        self.assertEqual(hub.data['temp_pufferspeicher'], 1.0)
        self.assertEqual(hub.diagnostics['poll_requested'], 21)
        hub.async_remove_parameter_sensor(first)
        await hub.async_refresh_modbus_data()
        self.assertEqual(hub.diagnostics['poll_requested'], 21)
        hub.async_remove_parameter_sensor(second)
        await hub.async_refresh_modbus_data()
        self.assertEqual(hub.diagnostics['poll_requested'], 20)
        self.assertNotIn('temp_pufferspeicher', hub.data)
        await hub.async_shutdown()

    async def test_extra_binary_and_unsupported(self):
        hub, hp = self.make_hub(invalid=('MP', 5))
        hub.async_add_parameter_sensor('temp_pufferspeicher', lambda: None)
        hub.async_add_parameter_sensor('mkr1_pump', lambda: None)
        self.assertTrue(await hub.async_refresh_modbus_data())
        self.assertIs(hub.data['mkr1_pump'], True)
        self.assertNotIn('temp_pufferspeicher', hub.data)
        self.assertEqual(hub.diagnostics['poll_partials'], 1)
        self.assertEqual(hub.diagnostics['poll_requested'], 22)
        await hub.async_shutdown()

    def test_extra_metadata(self):
        hub, hp = self.make_hub()
        extras = {p.key: p for p in hub.extra_parameters}
        self.assertEqual(len(extras), 311)
        self.assertEqual(len([p for p in extras.values() if p.default_enabled]), 11)
        self.assertFalse(extras['temp_pufferspeicher'].default_enabled)
        self.assertEqual(extras['temp_pufferspeicher'].unit, '°C')
        self.assertEqual(extras['mkr1_pump'].entity_type, 'binary_sensor')
        for p in extras.values():
            self.assertNotIn(p.address, {('SP', 8), ('SP', 14), ('SP', 286), ('SP', 415)})

    async def test_energy_statistics_and_meter_recovery(self):
        self.install_sensor_stubs()
        from _heliotherm_polling_test.sensor import NativeCalculatedSensor, NativeCatalogueSensor
        from _heliotherm_polling_test.native_efficiency import CALCULATIONS
        hub, hp = self.make_hub()
        self.addAsyncCleanup(hub.async_shutdown)
        raw = {}
        for n in (52, 53, 54, 55, 75, 83, 84, 89):
            point = hub.parameter_index[f'mp_{n:03}']
            entity = raw[n] = NativeCatalogueSensor('test', hub, {}, point)
            await entity.async_added_to_hass()
            self.assertEqual(entity._attr_native_unit_of_measurement,
                             {83: 'W', 89: 'kW'}.get(n, 'kWh'))
            self.assertEqual(entity._attr_device_class, 'POWER' if n in (83, 89) else 'ENERGY')
            expected = ('measurement' if n in (83, 89) else
                        'total_increasing' if n in (53, 55, 75) else None)
            self.assertEqual(getattr(entity, '_attr_state_class', None), expected)
        calculated = {}
        for c in CALCULATIONS:
            sensor = calculated[c.key] = NativeCalculatedSensor('test', hub, {}, c)
            await sensor.async_added_to_hass()
            self.assertEqual(getattr(sensor, '_attr_state_class', None),
                             'measurement' if c.instantaneous else None)

        for heat, electricity, key in ((52, 53, 'cop_heating_cumulative'),
                                       (54, 55, 'cop_dhw_cumulative'),
                                       (84, 75, 'cop_overall_cumulative')):
            with self.subTest(meter=electricity):
                for thermal, consumption, expected_raw, expected_cop in (
                    ('400', '100', 100, 4), ('408', '102', 102, 4),
                    ('410', 'nan', None, None), ('412', '-1', None, None),
                    ('416', '104', 104, 4), ('0', '0', 0, None),
                    ('7', '2', 2, 3.5), ('invalid', '3', 3, None),
                    ('12', '4', 4, 3),
                ):
                    hp.overrides.update({('MP', heat): thermal, ('MP', electricity): consumption})
                    self.assertTrue(await hub.async_refresh_modbus_data())
                    self.assertEqual(raw[electricity].available, expected_raw is not None)
                    self.assertEqual(raw[electricity].native_value, expected_raw)
                    self.assertEqual(calculated[key].native_value, expected_cop)
                    self.assertTrue(raw[83].available)
                    if expected_raw is None:
                        self.assertEqual(hub.diagnostics['conversion_failure_addresses'],
                                         [f'MP {electricity}'])

        hp.overrides[('MP', 89)] = '-2.5'
        self.assertTrue(await hub.async_refresh_modbus_data())
        self.assertEqual(raw[89].native_value, -2.5)
        self.assertFalse(calculated['cop_instantaneous'].available)

    async def test_efficiency_subscriptions_and_metadata(self):
        self.install_sensor_stubs()
        from _heliotherm_polling_test.sensor import NativeCalculatedSensor, NativeCatalogueSensor
        from _heliotherm_polling_test.native_efficiency import CALCULATIONS
        hub, hp = self.make_hub()
        calc = NativeCalculatedSensor('test', hub, {}, CALCULATIONS[0])
        raw = NativeCatalogueSensor('test', hub, {}, hub.parameter_index['mp_083'])
        self.assertFalse(calc._attr_entity_registry_enabled_default)
        self.assertEqual(calc._attr_unique_id, 'test_native_cop_instantaneous')
        await raw.async_added_to_hass()
        await calc.async_added_to_hass()
        hp.overrides.update({('MP', 83): '2170', ('MP', 89): '9.2', ('MP', 30): '1'})
        await hub.async_refresh_modbus_data()
        self.assertEqual(hub.diagnostics['poll_requested'], 22)
        self.assertEqual(calc.native_value, 4.24)
        self.assertTrue(calc.available)
        hp.overrides[('MP', 83)] = '0'
        await hub.async_refresh_modbus_data()
        self.assertFalse(calc.available)
        hp.overrides[('MP', 83)] = '2170'
        hp.invalid = ('MP', 89)
        await hub.async_refresh_modbus_data()
        self.assertFalse(calc.available)
        hp.invalid = None
        await hub.async_refresh_modbus_data()
        self.assertEqual(calc.native_value, 4.24)
        await calc.async_will_remove_from_hass()
        await hub.async_refresh_modbus_data()
        self.assertEqual(hub.diagnostics['poll_requested'], 21)
        await raw.async_will_remove_from_hass()
        await hub.async_refresh_modbus_data()
        self.assertEqual(hub.diagnostics['poll_requested'], 20)
        for n in (53, 55, 75):
            entity = NativeCatalogueSensor('test', hub, {}, hub.parameter_index[f'mp_{n:03}'])
            self.assertEqual(entity._attr_state_class, 'total_increasing')
        for n in (52, 54, 84):
            entity = NativeCatalogueSensor('test', hub, {}, hub.parameter_index[f'mp_{n:03}'])
            self.assertIsNone(getattr(entity, '_attr_state_class', None))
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
