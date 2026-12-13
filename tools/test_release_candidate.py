"""Offline packaging checks, no network or hardware."""
import shutil
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile
from build_release_candidate import ROOT, build, collect


class ReleaseTests(unittest.TestCase):
    def test_reproducible_zip(self):
        with tempfile.TemporaryDirectory() as tmp:
            a = Path(tmp) / 'a/ha_heliotherm.zip'
            b = Path(tmp) / 'b/ha_heliotherm.zip'
            self.assertEqual(build(ROOT, a), build(ROOT, b))
            with ZipFile(a) as z:
                self.assertIn('manifest.json', z.namelist())
                self.assertEqual(set(z.namelist()), set(collect(ROOT)))
                self.assertFalse(any('__pycache__' in n or n.endswith('.pyc') for n in z.namelist()))

    def test_tag_mismatch(self):
        with self.assertRaises(ValueError):
            collect(ROOT, 'v0.0.0')
        collect(ROOT, 'v' + __import__('json').loads((ROOT / 'custom_components/ha_heliotherm/manifest.json').read_text())['version'])

    def test_unexpected_and_missing_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copytree(ROOT / 'custom_components', root / 'custom_components')
            shutil.copy(ROOT / 'hacs.json', root)
            base = root / 'custom_components/ha_heliotherm'
            unexpected = base / 'private.csv'
            unexpected.write_text('test')
            with self.assertRaises(ValueError):
                collect(root)
            unexpected.unlink()
            (base / 'native_efficiency.py').unlink()
            with self.assertRaises(ValueError):
                collect(root)

    def test_no_build_inside_integration(self):
        with self.assertRaises(ValueError):
            build(ROOT, ROOT / 'custom_components/ha_heliotherm/ha_heliotherm.zip')


if __name__ == '__main__':
    unittest.main(verbosity=2)
