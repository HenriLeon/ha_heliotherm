"""Build the standalone review from the shipped setup translations."""
import json
from pathlib import Path
import sys

tools = Path(__file__).resolve().parent
translations = tools.parent / 'custom_components/ha_heliotherm/translations'
texts = {}
for lang in ('de', 'en'):
    source = json.loads((translations / f'{lang}.json').read_text(encoding='utf8'))
    texts[lang] = {key: source[key] for key in ('config', 'options')}
template = (tools / 'setup_preview.html').read_text(encoding='utf8')
payload = json.dumps(texts, ensure_ascii=False).replace('<', r'\u003c')
Path(sys.argv[1]).write_text(template.replace('__TEXTS__', payload), encoding='utf8')
