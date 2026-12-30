"""Pure calculation tests; no HA, serial or network required."""
import unittest
from test_native_polling import load_catalogue
from _heliotherm_polling_test.native_efficiency import CALCULATIONS


class EfficiencyTests(unittest.TestCase):
    def test_controller_and_recorder_examples(self):
        readings = dict(mp_083=2190, mp_089=9.0, on_off_verdichter='on',
                        mp_052=6395.79, mp_053=1430.61, mp_054=929.08,
                        mp_055=286.82, mp_084=7324.9, mp_075=1717.4)
        for total, heating, dhw in [('mp_084', 'mp_052', 'mp_054'),
                                   ('mp_075', 'mp_053', 'mp_055')]:
            self.assertEqual(round(readings[heating] + readings[dhw], 1), readings[total])
        self.assertEqual([c.calculate(readings) for c in CALCULATIONS[:4]],
                         [4.11, 4.47, 3.24, 4.27])

    def test_examples(self):
        data = dict(mp_089=9.2, mp_083=2170, on_off_verdichter='on', mp_052=5053.52,
                    mp_053=1113.39, mp_054=817.66, mp_055=252.17, mp_084=5871.2,
                    mp_075=1365.6, sp_173=600, mp_041=1549, sp_171=84, sp_375=194)
        self.assertEqual([c.calculate(data) for c in CALCULATIONS], [4.24, 4.54, 3.24, 4.3, 23.24, 25.98])

    def test_missing_invalid_and_zero_denominator(self):
        for c in CALCULATIONS:
            for bad in (None, 0, -1, float('nan'), float('inf'), True, '1'):
                self.assertIsNone(c.calculate({c.numerator: 1, c.denominator: bad, 'on_off_verdichter': 'on'}))
            self.assertIsNone(c.calculate({c.denominator: 1}))
            self.assertIsNone(c.calculate({c.numerator: -1, c.denominator: 1, 'on_off_verdichter': 'on'}))

    def test_instantaneous_idle_and_negative_heat(self):
        c = CALCULATIONS[0]
        for power, thermal, status in ((100, 0, 'on'), (100, -1, 'on'), (100, 1, 'off'), (0, 0, 'off')):
            self.assertIsNone(c.calculate(dict(mp_083=power, mp_089=thermal, on_off_verdichter=status)))

    def test_sources_and_keys(self):
        index = load_catalogue()
        self.assertEqual(len({c.key for c in CALCULATIONS}), len(CALCULATIONS))
        for c in CALCULATIONS:
            self.assertTrue(all(k in index and not index[k].legacy for k in c.sources))


if __name__ == '__main__':
    unittest.main(verbosity=2)
