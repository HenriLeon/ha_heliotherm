"""Offline consistency tests for the generated public parameter reference."""
import csv
import io
import json
import unittest
from generate_parameter_reference import (CATALOGUE, ROOT, reference_rows, render_csv,
                                          render_markdown, csv_safe, load_catalogue)


class ReferenceTests(unittest.TestCase):
    def setUp(self):
        self.rows = reference_rows()
        self.by_address = {r['address']: r for r in self.rows}

    def test_coverage_and_privacy(self):
        entries = json.loads(CATALOGUE.read_text(encoding='utf-8'))['parameters']
        expected = {f'{e["type"]} {e["number"]}' for e in entries
                    if e['category_proposed'] != 'credentials' and e['exposure'] != 'excluded_sensitive'
                    and (e['type'], e['number']) != ('SP', 415)}
        self.assertEqual(len(self.rows), len(self.by_address))
        self.assertEqual(set(self.by_address), expected)
        self.assertNotIn('SP 415', self.by_address)
        self.assertNotIn('Pairingcode:', render_csv(self.rows))
        self.assertTrue(all(r['current_write_policy'] == 'read_only' and not r['write_verified'] for r in self.rows))

    def test_actual_loader(self):
        index = load_catalogue()
        self.assertEqual({r['entity_key'] for r in self.rows if r['entity_key']}, set(index))
        for p in index.values():
            row = self.by_address[f'{p.kind} {p.number}']
            self.assertEqual(row['default_activation'], 'always_polled_legacy' if p.legacy else 'enabled' if p.default_enabled else 'disabled')
        for address in ('SP 8', 'SP 14', 'SP 286'):
            self.assertEqual(self.by_address[address]['entity_availability'], 'not_exposed')

    def test_menu_guides(self):
        from menu_reference import render_guides
        import re
        guides = render_guides(self.rows, CATALOGUE, str)
        for name, text in guides.items():
            codes = re.findall(r'^\| .*?\(([MS]P\d+)\)(?: †)?(?: \(\?\))? \|', text, re.M)
            self.assertCountEqual(codes, [r['address'].replace(' ', '') for r in self.rows])
            self.assertNotIn('(SP415)', text)
            self.assertIn('Party M1 – VL_T min (SP250)' if 'DE' in name else
                          'Mixing circuit 1 party minimum flow temperature (SP250)', text)
            self.assertIn('1 = Ja' if 'DE' in name else '1 = Yes', text)
        self.assertTrue(all(r['translation_status']=='present' for r in self.rows))

    def test_manual_topics_and_unresolved_addresses(self):
        from build_menu_preview import catalogue
        items = {item['code']: item for item in catalogue(self.rows)}
        for code, page, de, en in [('MP19', 43, 'RT4', 'RT4'),
                                   ('MP96', 52, 'GTO-Temp.', 'GTO temperature'),
                                   ('SP460', 52, 'Minwert', 'Minimum')]:
            item = items[code]
            self.assertEqual(item['page'], page)
            self.assertEqual(item['specialist'], page == 52)
            self.assertEqual([path.split(' › ')[-1] for path in item['path']], [de, en])
        for code in ('MP57', 'MP66', 'MP75', 'MP84', 'SP10', 'SP11', 'SP174',
                     'SP395', 'SP396', 'SP397', 'SP398'):
            self.assertIsNone(items[code]['page'], code)

    def test_reviewed_terminology(self):
        from menu_reference import OPEN_TERMS, render_guides
        import re
        guides = render_guides(self.rows, CATALOGUE, str)
        for text in guides.values():
            self.assertCountEqual(re.findall(r'\((SP\d+)\) † \(\?\)', text), OPEN_TERMS)
        for n, token in [(1,'TBF'), (141,'VNG'), (256,'uHGmin'), (349,'SG'),
                         (403,'AH_ZP'), (431,'FWP'), (458,'KKM'), (461,'WWP')]:
            for lang in ('de', 'en'):
                self.assertIn(token, self.by_address[f'SP {n}']['description_'+lang])
        self.assertEqual(self.by_address['SP 432']['description_en'], 'External compressor speed setpoint')
        self.assertEqual(self.by_address['SP 452']['description_de'], 'Externer Drehzahlsollwert')
        self.assertEqual(self.by_address['SP 221']['controller_name'], 'MKR1 Betriebsart')
        self.assertEqual(self.by_address['SP 231']['controller_name'], 'MKR2 RLT_max')

    def test_translation_gaps(self):
        for row in self.rows:
            self.assertEqual(row['translation_status'], 'present' if row['description_en'] and row['description_de'] else 'needs_review')
            self.assertTrue(row['controller_name'])
            self.assertTrue(row['functional_group'])

    def test_deterministic_outputs(self):
        for name, rendered in [('PARAMETERS.csv', render_csv(self.rows)), ('PARAMETERS.md', render_markdown(self.rows))]:
            self.assertEqual((ROOT / 'docs' / name).read_text(encoding='utf-8'), rendered)
        self.assertEqual(len(list(csv.DictReader(io.StringIO(render_csv(self.rows))))), len(self.rows))
        self.assertEqual(csv_safe('=1+1'), "'=1+1")
        self.assertEqual(csv_safe('  @test'), "'  @test")


if __name__ == '__main__':
    unittest.main(verbosity=2)
