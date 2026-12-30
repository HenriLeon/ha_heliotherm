"""Build a reproducible local test ZIP; never publish or contact hardware."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import re
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
DOMAIN = 'ha_heliotherm'
REQUIRED = {'__init__.py', 'manifest.json', 'parameter_catalogue.json', 'strings.json',
            'config_flow.py', 'native_hub.py', 'native_efficiency.py', 'translations/en.json',
            'translations/de.json', 'services.py', 'services.yaml', 'sensor.py', 'number.py', 'select.py'}


def collect(root, tag=None):
    base = root / 'custom_components' / DOMAIN
    manifest = json.loads((base / 'manifest.json').read_text(encoding='utf-8'))
    hacs = json.loads((root / 'hacs.json').read_text(encoding='utf-8'))
    version = manifest['version']
    if manifest['domain'] != DOMAIN or not re.fullmatch(r'\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?', version):
        raise ValueError('Invalid domain or version')
    if tag is not None and tag != 'v' + version:
        raise ValueError('Tag must match manifest version exactly')
    if hacs.get('zip_release') is not True or hacs.get('filename') != DOMAIN + '.zip':
        raise ValueError('HACS ZIP configuration mismatch')
    files = {}
    required = REQUIRED.copy()
    for path in sorted(base.rglob('*')):
        if path.is_symlink():
            raise ValueError(f'Symlink not allowed: {path.name}')
        if not path.is_file():
            continue
        rel = path.relative_to(base).as_posix()
        if '__pycache__' in path.parts or path.suffix == '.pyc':
            continue
        if not (re.fullmatch(r'[a-z_]+\.py', rel) or rel in {'manifest.json', 'strings.json', 'parameter_catalogue.json', 'services.yaml'}
                or re.fullmatch(r'translations/[A-Za-z-]+\.json', rel)):
            raise ValueError(f'Unexpected integration file: {rel}')
        data = path.read_bytes().replace(b'\r\n', b'\n')
        if path.suffix == '.json':
            json.loads(data)
        elif path.suffix == '.py':
            for node in ast.walk(ast.parse(data, filename=rel)):
                # "from . import X" can refer to a class exported by __init__.
                if isinstance(node, ast.ImportFrom) and node.level == 1 and node.module:
                    required.add(node.module.split('.')[0] + '.py')
        files[rel] = data
    if not required <= files.keys():
        raise ValueError(f'Missing required files: {required - files.keys()}')
    return files


def build(root, output, tag=None):
    files = collect(root, tag)
    output = Path(output)
    if output.name != DOMAIN + '.zip' or output.resolve().is_relative_to((root / 'custom_components').resolve()):
        raise ValueError('Use ha_heliotherm.zip outside custom_components')
    output.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(output, 'w') as archive:
        for name, data in sorted(files.items()):
            info = ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, data, compress_type=ZIP_DEFLATED, compresslevel=9)
    with ZipFile(output) as archive:
        if archive.testzip() is not None or {n: archive.read(n) for n in archive.namelist()} != files:
            raise ValueError('ZIP validation failed')
    return hashlib.sha256(output.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / 'dist' / 'ha_heliotherm.zip')
    parser.add_argument('--tag', help='Optional expected tag, not a tag creation operation')
    args = parser.parse_args()
    print(f'SHA256 {build(ROOT, args.output, args.tag)}  {args.output}')
    print('Local candidate only; no release published.')


if __name__ == '__main__':
    main()
