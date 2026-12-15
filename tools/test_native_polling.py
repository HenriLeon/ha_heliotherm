"""Offline tests: no Home Assistant, serial dependency or network required."""
import sys
import threading
import types
import unittest
from pathlib import Path

PACKAGE = Path(__file__).resolve().parents[1] / 'custom_components' / 'ha_heliotherm'
package = types.ModuleType('_heliotherm_polling_test')
package.__path__ = [str(PACKAGE)]
sys.modules[package.__name__] = package
from _heliotherm_polling_test.native_polling import (  # noqa: E402
    NativePollingEngine, PollSettings, load_catalogue, select_parameters,
)


class FakeHeatpump:
    def __init__(self, index, invalid=None, mismatch=None, wrong_id=None, gate=None):
        self.index = {p.address: p for p in index.values()}
        self.invalid, self.mismatch, self.wrong_id, self.gate = invalid, mismatch, wrong_id, gate
        self.requests = []
        self.overrides = {}
        self.closed = self.logged_out = False

    def open_connection(self):
        pass

    def login(self):
        if self.gate:
            self.gate[0].set()
            if not self.gate[1].wait(5):
                raise TimeoutError()

    def send_request(self, request):
        self.requests.append(request)
        kind, number = request.split(',NR=')
        self.address = kind, int(number)

    def read_response(self):
        p = self.index[self.address]
        if self.address == self.invalid:
            return 'ERR,INVALID IDX'
        kind = 'SP' if self.address == self.mismatch else p.kind
        identifier = '99999' if self.address == self.wrong_id else p.controller_id
        return f'{kind},NR={p.number},ID={identifier},NAME={p.name},VAL={self.overrides.get(self.address, "1")}'

    def logout(self):
        self.logged_out = True

    def close_connection(self):
        self.closed = True


class PollingTests(unittest.TestCase):
    def setUp(self):
        self.index = load_catalogue()
        self.settings = PollSettings(delay_ms=0)

    def engine(self, **kwargs):
        self.hp = FakeHeatpump(self.index, **kwargs)
        return NativePollingEngine(lambda timeout: self.hp, self.settings)

    def test_advisory_applicability(self):
        from _heliotherm_polling_test.native_applicability import applicability_attributes as attrs
        index = load_catalogue()
        p = index['mp_069']
        self.assertEqual(attrs(p, {'sp_222': 0})['applicability'], 'not_applicable')
        self.assertEqual(attrs(p, {'sp_222': 2})['applicability'], 'unknown')
        self.assertEqual(attrs(p, {})['applicability'], 'unknown')
        self.assertEqual(attrs(index['sp_222'], {'sp_222': 0})['applicability'], 'applicable')
        self.assertEqual(attrs(index['mkr1_flow_temperature'], {'sp_199': 2})['applicability'], 'applicable')
        self.assertEqual(attrs(index['mp_105'], {'mp_105': 0})['applicability'], 'unconfirmed')
        self.assertEqual(attrs(index['mp_105'], {'mp_105': 26})['applicability'], 'applicable')
        self.assertEqual(attrs(index['mp_076'], {'mp_076': 0})['applicability'], 'unconfirmed')

    def test_legacy_selection(self):
        selected = select_parameters(self.index)
        self.assertEqual(len(selected), 20)
        self.assertIn('temp_kodensation', [p.key for p in selected])
        self.assertTrue(all(p.legacy for p in selected))

    def test_refined_catalogue_units(self):
        by_address = {p.address: p for p in self.index.values()}
        for number, unit in {28: 'K', 74: 'K', 100: 'bar', 105: 'bar',
                             110: '°C', 125: 'K', 135: '°C', 214: 'K',
                             347: '°C'}.items():
            self.assertEqual(by_address[('SP', number)].unit, unit)
        for number in (29, 130, 136, 220, 361):
            self.assertIsNone(by_address[('SP', number)].unit)

    def test_runtime_metadata(self):
        for number in (11, 154, 157, 160, 163, 166):
            parameter = self.index[f'sp_{number:03}']
            self.assertEqual(parameter.unit, 's')
            self.assertEqual(parameter.value_type, 'integer')
            self.assertEqual(parameter.possible_saturation_value,
                             999999 if number == 160 else None)
        self.assertIsNone(self.index['sp_174'].unit)

    def test_sensitive_exclusion(self):
        self.assertNotIn(('SP', 415), [p.address for p in self.index.values()])
        with self.assertRaises(KeyError):
            select_parameters(self.index, ['pairing_code'])

    def test_settings_validation(self):
        for kwargs in ({'interval': 29}, {'delay_ms': -1}, {'timeout': 16}, {'interval': True}):
            with self.assertRaises(ValueError):
                PollSettings(**kwargs)

    def test_success_and_deduplication(self):
        engine = self.engine()
        result = engine.poll(['temp_pufferspeicher', 'hkr_curve_upper', 'temp_pufferspeicher'])
        self.assertEqual(result.status, 'success')
        self.assertEqual(result.requested, 22)
        self.assertEqual(len(result.values), 22)
        self.assertEqual(result.values['hkr_curve_upper'], '1')
        self.assertTrue(self.hp.closed and self.hp.logged_out)
        self.assertTrue(all(r.startswith(('MP,NR=', 'SP,NR=')) for r in self.hp.requests))

    def test_invalid_index_is_partial(self):
        result = self.engine(invalid=('MP', 0)).poll()
        self.assertEqual(result.status, 'partial')
        self.assertEqual(result.unsupported, ('temp_aussen',))
        self.assertEqual(len(result.values), 19)

    def test_mismatch_discards_cycle(self):
        result = self.engine(mismatch=('MP', 3)).poll()
        self.assertEqual(result.status, 'failed')
        self.assertFalse(result.values)
        self.assertLess(len(self.hp.requests), 20)
        self.assertTrue(self.hp.closed)

    def test_wrong_id_discards_cycle(self):
        result = self.engine(wrong_id=('MP', 3)).poll()
        self.assertEqual(result.status, 'failed')
        self.assertFalse(result.values)

    def test_concurrent_poll_skipped(self):
        entered, release = threading.Event(), threading.Event()
        engine = self.engine(gate=(entered, release))
        worker = threading.Thread(target=engine.poll)
        worker.start()
        try:
            self.assertTrue(entered.wait(2))
            self.assertEqual(engine.poll().status, 'skipped')
        finally:
            release.set()
            worker.join(5)
        self.assertFalse(worker.is_alive())
        self.assertEqual(len(self.hp.requests), 20)

    def test_failed_stream_not_logged_out(self):
        engine=self.engine(mismatch=('MP',3))
        self.assertEqual(engine.poll().status,'failed')
        self.assertTrue(self.hp.closed)
        self.assertFalse(self.hp.logged_out)

    def test_logout_failure_closes_and_discards_cycle(self):
        engine=self.engine()
        def bad_logout():
            raise OSError('fixture')
        self.hp.logout=bad_logout
        result=engine.poll()
        self.assertEqual(result.status,'failed')
        self.assertFalse(result.values)
        self.assertTrue(self.hp.closed)

    def test_factory_failure_and_recovery(self):
        hp = FakeHeatpump(self.index)
        calls = []
        def factory(timeout):
            calls.append(timeout)
            if len(calls) == 1:
                raise OSError()
            return hp
        engine = NativePollingEngine(factory, self.settings)
        self.assertEqual(engine.poll().status, 'failed')
        self.assertEqual(engine.poll().status, 'success')
        self.assertEqual(calls, [5, 5])


if __name__ == '__main__':
    unittest.main(verbosity=2)
