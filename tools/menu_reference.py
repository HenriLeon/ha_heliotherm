"""Generate one guide per language from the same rows as the dashboard."""
from collections import defaultdict
import json

from build_menu_preview import catalogue

OPEN_TERMS = {f'SP{n}' for n in (
    1, 58, 66, 141, 151, 187, 256, 288, 289, 290, 291, 302, 309, 310, 349,
    376, 395, 396, 397, 398, 403, 412, 431, 452, 457, 458, 461)}

STEPS = {'SP49':'1 s', 'SP50':'1 s', 'SP69':'0.5 °C', 'SP71':'1 K', 'SP72':'1 K'}
TIMER = {'0':{'de':'Nein','en':'No'}, '1':{'de':'Ja','en':'Yes'}}


def render_guides(rows, source, md):
    entries = {e['type'] + str(e['number']): e for e in
               json.loads(source.read_text(encoding='utf8'))['parameters']}
    groups = defaultdict(list)
    items = catalogue(rows)
    for item, row in zip(items, rows, strict=True):
        assert item['code'] == row['address'].replace(' ', '')
        groups[item['page'], tuple(item['path'])].append((item, row))
    cited = sum(bool(i['page']) for i in items)
    review = sum(i['review'] for i in items)
    result = {}
    for lang, idx in [('de',0), ('en',1)]:
        def t(de, en):
            return (de, en)[idx]

        lines = [
            t('# HaHeliotherm · Parameter nach Menü', '# HaHeliotherm · Parameters by menu'), '',
            t('[English](PARAMETER_EN.md) · [Katalog](PARAMETERS.md)',
              '[Deutsch](PARAMETER_DE.md) · [Catalogue](PARAMETERS.md)'), '',
            t(f'**{len(items)} Parameter** · {cited} mit Menübezug · {len(items)-cited} vorläufig zugeordnet.',
              f'**{len(items)} parameters** · {cited} linked to menu topics · {len(items)-cited} provisional placements.'), '',
            t('Suche nach einem Namen oder Code, etwa **Betriebsart (SP13)**. Die Menüpfade beginnen im Hauptmenü. '
              'Die Seiten beziehen sich auf das [Brötje Installationshandbuch 7709620-05](https://polo.broetje.de/pdf/7709620%3D1%3Dpdf_%28bdr_a4_manual%29%3Dde-de_ih_bsw_neo.pdf#page=40) ([Zeitprogramme, S. 42](https://polo.broetje.de/pdf/7709620%3D1%3Dpdf_%28bdr_a4_manual%29%3Dde-de_ih_bsw_neo.pdf#page=42)). Die Adressen stammen aus dem Projektkatalog.',
              'Search by name or code, such as **Operating mode (SP13)**. Paths start at the main menu. '
              'Pages refer to [Brötje installation manual 7709620-05](https://polo.broetje.de/pdf/7709620%3D1%3Dpdf_%28bdr_a4_manual%29%3Dde-de_ih_bsw_neo.pdf#page=40) ([Schedules, p. 42](https://polo.broetje.de/pdf/7709620%3D1%3Dpdf_%28bdr_a4_manual%29%3Dde-de_ih_bsw_neo.pdf#page=42)). Addresses come from the project catalogue.'), '',
            t('**Fachmann** kennzeichnet die violette, schreibgeschützte Ansicht. Die Zuordnung ist eine Orientierung. '
              'Der Regler kann je nach Ausstattung Menüs ausblenden. Die Spalte „Regler“ enthält die technische Originalbezeichnung.',
              '**Specialist** identifies the purple read-only view. Classification is a guide. '
              'The controller may hide menus depending on equipment. The controller column preserves the original technical label.'), '',
            t('Grenzen sind Rohdaten einer BSW NEO 12 mit DI 3.1.5. Daraus ergibt sich keine Schreibfreigabe. '
              'Einheiten sind vorläufig. Nur bekannte Schritte und Zustände sind aufgeführt. Ein Strich bedeutet fehlende Angaben.',
              'Bounds are raw metadata from a BSW NEO 12 with DI 3.1.5. They do not authorise changes. '
              'Units are provisional. Only known steps and states are listed. A dash means information is unavailable.'), '',
            t(f'† {review} Benennungen beruhen auf Reglertexten. Bei {len(OPEN_TERMS)} davon ist die Bedeutung oder die Zuordnung noch offen (?).',
              f'† {review} terms are based on controller labels. Of these, {len(OPEN_TERMS)} still need clarification of meaning or mapping (?).'), '',
            t('**Zeitprogramme › ZP Mischer 2** kann bei fehlendem Mischkreis am Gerät ausgeblendet sein. '
              'Sieben identische Ganztagseinträge pro Tag sind dann Standardwerte. Es ist keine Korrektur nötig.',
              '**Schedules › Mixer 2** may be hidden at the controller when the circuit is absent. '
              'Seven identical full-day slots per day are then unused defaults. No correction is required.'), '',
        ]
        lines.extend([t(
            'An der geprüften BSW NEO 12 (DI 3.1.5) wurden Betriebsart (SP13), Schaltuhr (SP51) und Party M1 – VL_T min (SP250) über HA geändert und zurückgestellt. Beide Zustände wurden am Regler bestätigt. Bei Party M1 zeigte das Gerät VL_T, obwohl der Rohtext RLT nennt. Die Tests erteilen keine Schreibfreigabe.',
            'On the tested BSW NEO 12 (DI 3.1.5), operating mode (SP13), circulation timer (SP51) and mixing circuit 1 party minimum flow temperature (SP250) were changed and restored through HA. Both states were checked at the controller. Its mixer display uses VL_T despite the raw RLT label. These checks do not enable writes.'
        ), ''])
        lines.extend([
            t('## Hinweise zur Zuordnung', '## Interpreting menu entries'), '',
            t('- Die Seiten 43 und 52 bezeichnen Menügruppen. RT4 (MP19) setzt Mischer 2 mit Raumbedienteil 4 voraus (S. 73). GTO-Temp. (MP96) und der Minwert bei Abtauung (SP460) stehen unter VD-Mod (S. 78). Diese Themenverweise belegen keine Adressen am Gerät.',
              '- Pages 43 and 52 identify menu groups. RT4 (MP19) requires mixer 2 with room unit 4 (p. 73). GTO temperature (MP96) and minimum defrost modulation (SP460) appear under compressor modulation (p. 78). These topic references do not verify device addresses.'),
            t('- Die Heizkurve auf S. 45 führt RL Soll 18 °C (SP80) und Heizgrenze (SP76) getrennt. Bei RL_T oder PU_T steht der Sollwert rechts (S. 38). Gleiche gerundete Werte unterscheiden MP57 und MP66 nicht.',
              '- The heating curve on p. 45 lists the return target at 18 °C (SP80) separately from the heating limit (SP76). On the RL_T or PU_T line the target is on the right (p. 38). Identical rounded values cannot distinguish MP57 from MP66.'),
            t('- SP11 zählt im beobachteten Lauf aufwärts und bei Sperrzeit abwärts. SP174 kann zeitversetzt aktualisiert werden. Die Zuordnung zu „Läuft seit“ bleibt offen.',
              '- On the tested unit SP11 counted up during operation and down during lockout. SP174 may update later. The source of the running timer remains unconfirmed.'),
            t('- MP75 und MP84 entsprechen auf der geprüften Anlage den gerundeten Summen aus Heizkreis und Warmwasser (S. 59). Für die Bilanz entweder die Summe oder die Teilwerte verwenden.',
              '- On the tested unit MP75 and MP84 matched the rounded sums for heating and hot water (p. 59). Count either the total or its components in energy reports.'),
            t('- S. 74 nennt Jahreswerte für Verdichter und zweite Stufe. SP395 passt zum angezeigten Datum im Format JJMMTT. SP396 stimmt beim Vergleich mit den Verdichterstunden seit diesem Datum überein. Zählerzuordnung und Reihenfolge von SP397 und SP398 bleiben offen.',
              '- Page 74 lists annual counters for both compressor and second stage. SP395 matched the date shown in YYMMDD format. SP396 matched compressor hours accumulated since that date in one comparison. The counter identity and ordering of SP397 and SP398 remain unconfirmed.'), ''])
        for (page, path), members in sorted(groups.items(), key=lambda g:(g[0][0] or 999, g[0][1][idx])):
            ref = (t('S. ', 'p. ') + str(page)) if page else t('vorläufig','provisional')
            lines.extend([f'## {path[idx]} · {ref}', '',
                          t('| Bezeichnung | Regler | Menüebene | Einheit | Min … Max | Schritt oder Zustände |',
                            '| Parameter | Controller | Menu level | Unit | Min … Max | Step or states |'),
                          '|---|---|---|---|---|---|'])
            for item, row in members:
                code = item['code']
                e = entries[code]
                meta = e.get('metadata_observed') or {}
                bounds = '—'
                if 'MIN' in meta and 'MAX' in meta and meta['MIN'] != meta['MAX']:
                    bounds = f"{meta['MIN']} … {meta['MAX']}"
                states = TIMER if code == 'SP51' else e.get('enum_values', {})
                values = ' · '.join(f"{n} = {v[lang]}" for n,v in states.items())
                level = (t('Fachmann','Specialist') if item['specialist'] else
                         t('Eingeschränkt','Restricted') if item['restricted'] else
                         'Standard' if page else t('Offen','Unknown'))
                label = f"{item['names'][idx]} ({code})" + (' †' if item['review'] else '')
                if code in OPEN_TERMS:
                    label += ' (?)'
                fields = [label, item['raw'], level, row['unit_proposed'] or '—', bounds,
                          values or STEPS.get(code, '—')]
                lines.append('| ' + ' | '.join(md(x) for x in fields) + ' |')
            lines.append('')
        result['PARAMETER_' + lang.upper() + '.md'] = '\n'.join(lines)
    return result
