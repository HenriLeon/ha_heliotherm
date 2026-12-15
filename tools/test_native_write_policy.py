"""No hardware, transport or Home Assistant dependency."""
import importlib.util
from pathlib import Path
import sys
import unittest
from decimal import Decimal

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('native_write_policy', ROOT / 'custom_components/ha_heliotherm/native_write_policy.py')
policy = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = policy
spec.loader.exec_module(policy)


class WritePolicyTests(unittest.TestCase):
    def test_room_bounds(self):
        for value in (10, 20, 20.5, 25):
            self.assertEqual(policy.validate_candidate('SP', 69, value), Decimal(str(value)))

    def test_offsets(self):
        for address, values in ((71, (1, 3, 10)), (72, (-10, -3, -1))):
            for value in values:
                self.assertEqual(policy.validate_candidate('SP', address, value), value)

    def test_outside_bounds(self):
        for address, value in ((69, 9.9), (69, 25.1), (71, 0), (71, 11), (72, 0), (72, -11)):
            with self.assertRaises(ValueError):
                policy.validate_candidate('SP', address, value)

    def test_off_step(self):
        for address, value in ((69, 20.01), (69, 20.1), (69, 20.4), (71, 3.5), (72, -3.5), (69, Decimal('20.50000000000000000000000000001'))):
            with self.assertRaises(ValueError):
                policy.validate_candidate('SP', address, value)

    def test_invalid_values(self):
        for value in (True, False, None, '20', float('nan'), float('inf'), Decimal('-Infinity'), Decimal('sNaN')):
            with self.assertRaises(ValueError):
                policy.validate_candidate('SP', 69, value)

    def test_invalid_addresses(self):
        for kind, number in (('MP', 69), ('SP', 415), ('SP', 13), ('SP', 69.0), ('sp', 69), ('SP', True), ([], 69)):
            with self.assertRaises(ValueError):
                policy.validate_candidate(kind, number, 20)

    def test_no_authorization(self):
        self.assertFalse(policy.APPROVED_WRITES)
        for kind, address, value in (('SP', 69, 20), ('SP', 71, 3), ('SP', 72, -3), ('SP', 415, 0), ('MP', 69, 20)):
            with self.assertRaises(PermissionError):
                policy.authorize_write(kind, address, value)

    def test_catalogue_evidence(self):
        import json
        rows = json.loads((ROOT / 'custom_components/ha_heliotherm/parameter_catalogue.json').read_text(encoding='utf-8'))['parameters']
        for key, rule in policy.CANDIDATES.items():
            row = next(r for r in rows if (r['type'], r['number']) == key)
            self.assertEqual(Decimal(row['metadata_observed']['MIN']), rule.minimum)
            self.assertEqual(Decimal(row['metadata_observed']['MAX']), rule.maximum)
            self.assertEqual(row['write_policy'], 'read_only')
            self.assertFalse(row['write_verified'])


    def test_installation_bounds(self):
        for value in (18, 20.5, 22):
            self.assertEqual(policy.validate_installation_candidate('SP', 69, value, (18, 22)), Decimal(str(value)))
        for value in (17.5, 22.5, 20.1, 20.15):
            with self.assertRaises(ValueError):
                policy.validate_installation_candidate('SP', 69, value, (18, 22))

    def test_missing_or_invalid_installation_bounds(self):
        for limits in (None, (), (18,), (18, 22, 23), [18, 22], (22, 18), (9, 22), (18, 26), (18.05, 22), (18.1, 22), (True, 22), (18, float('nan'))):
            with self.assertRaises(ValueError):
                policy.validate_installation_candidate('SP', 69, 20, limits)

    def test_negative_installation_bounds(self):
        self.assertEqual(policy.validate_installation_candidate('SP', 72, -3, (-5, -2)), -3)
        with self.assertRaises(ValueError):
            policy.validate_installation_candidate('SP', 72, -6, (-5, -2))

    def test_dhw_dependency_bounds(self):
        for requested, maximum, limits in ((50, 55, (45, 55)), (55, 55, (45, 60)), (50, 60, (45, 50))):
            self.assertEqual(policy.precheck_dhw_normal_bounds(requested, maximum, limits), requested)
        for requested, maximum, limits in ((56, 55, (45, 60)), (51, 60, (45, 50)), (44, 55, (45, 60)), (50, 45, (50, 55))):
            with self.assertRaises(ValueError):
                policy.precheck_dhw_normal_bounds(requested, maximum, limits)

    def test_dhw_invalid_dependency(self):
        for maximum in (None, True, '55', float('nan'), float('inf'), 44, 76):
            with self.assertRaises(ValueError):
                policy.precheck_dhw_normal_bounds(50, maximum, (45, 60))

    def test_dhw_invalid_inputs(self):
        for value in (None, True, '50', Decimal('NaN')):
            with self.assertRaises(ValueError):
                policy.precheck_dhw_normal_bounds(value, 55, (45, 60))
        for limits in (None, (60, 45), (9, 60), (45, 76), (45, float('inf'))):
            with self.assertRaises(ValueError):
                policy.precheck_dhw_normal_bounds(50, 55, limits)

    def test_extended_checks_do_not_authorize(self):
        policy.validate_installation_candidate('SP', 69, 20, (18, 22))
        policy.precheck_dhw_normal_bounds(50, 55, (45, 60))
        for address, value in ((69, 20), (83, 50), (347, 55)):
            with self.assertRaises(PermissionError):
                policy.authorize_write('SP', address, value)
        self.assertEqual(policy.validate_candidate('SP',83,50), 50)
        for address in (347,):
            with self.assertRaises(ValueError):
                policy.validate_candidate('SP', address, 50)
        self.assertFalse(policy.APPROVED_WRITES)

    def test_extended_trial_limits_and_dependencies(self):
        for n, low, high in ((76, 17, 18), (80, 24, 25), (81, 30, 31), (82, 40, 41), (83, 50, 51)):
            policy.validate_trial_limits(n, (low, high))
            with self.assertRaises(ValueError):
                policy.validate_trial_limits(n, (low, high+1))
        policy.validate_trial_transition(80, 24, 25, (24,25), {81:30,82:40,79:50})
        policy.validate_trial_transition(83, 50, 51, (50,51), {85:15,347:55})
        for deps in ({81:24,82:40,79:50}, {81:30,82:40,79:39}, {81:30,82:40}):
            with self.assertRaises(ValueError):
                policy.validate_trial_transition(80,24,25,(24,25),deps)
        for deps in ({85:15,347:50}, {85:15}, {85:15,347:76}):
            with self.assertRaises(ValueError):
                policy.validate_trial_transition(83,50,51,(50,51),deps)
        with self.assertRaises(ValueError):
            policy.validate_trial_transition(76,19,18,(17,18),{})

    def test_mixer_activation_and_mode_guards(self):
        for n,dep in ((200,199),(223,222)):
            policy.validate_trial_transition(n,20,20.5,(20,20.5),{dep:2})
            for bad in (0,1):
                with self.assertRaises(ValueError):
                    policy.validate_trial_transition(n,20,20.5,(20,20.5),{dep:bad})
        policy.validate_trial_transition(13,1,4,(1,4),{})
        for target in (2,3):
            with self.assertRaises(ValueError):
                policy.validate_trial_transition(13,1,target,(1,4),{})
        self.assertEqual(len(policy.CANDIDATES),24)

    def test_dhw_catalogue_evidence(self):
        import json
        rows = json.loads((ROOT / 'custom_components/ha_heliotherm/parameter_catalogue.json').read_text(encoding='utf-8'))['parameters']
        for address, label, low, high in ((83, 'WW Normaltemp.', 10, 75), (347, 'WW Normaltemp_Gw_max', 45, 75)):
            row = next(r for r in rows if r['type'] == 'SP' and r['number'] == address)
            self.assertEqual(row['controller_name'], label)
            self.assertEqual(Decimal(row['metadata_observed']['MIN']), low)
            self.assertEqual(Decimal(row['metadata_observed']['MAX']), high)
            self.assertEqual(row['write_policy'], 'read_only')
            self.assertFalse(row['write_verified'])


if __name__ == '__main__':
    unittest.main(verbosity=2)
