"""Preview or enable HaHeliotherm native monitoring entities via HA WebSocket.
Requires websocket-client. No direct heat pump communication or parameter writes.
"""
import argparse
import getpass
import json
import os
import re
import sys
from collections import defaultdict
from urllib.parse import urlsplit


def addresses(kind, *numbers):
    return tuple((kind, n) for n in numbers)


GROUPS = {
    'A': ('Hydraulic system', addresses('MP', 23, 60, 63, 65) + addresses('SP', 28, 29)),
    'B': ('Energy monitoring', addresses('MP', 52, 53, 54, 55, 75, 83, 84, 89)),
    'C': ('Heating circuit configuration', addresses('SP', *range(71, 80))),
    'D': ('Mixing circuit 1 configuration', addresses('SP', 199, 200, 205, 206, 207, 208, 209, 210, 211, 213, 214, 221)),
    'E': ('Compressor and modulation', addresses('SP', 10, 11, 12, 212, 245, 246, 247, 248, 315, 335, 345, 346, 416, 417)),
    'F': ('Domestic hot water configuration', addresses('SP', 5, 83, 84, 85, 86, 347)),
    'G': ('Pump regulation', addresses('SP', 35, 36, 37, 40, 41, 42, 43, 46, 47, 48, 215, 216, 217, 220, 356, 357, 358, 359, 369, 370, 371, 372, 373, 374)),
    'H': ('Electrical measurements', addresses('MP', *range(76, 83))),
    'I': ('Operating hours and switching counters', addresses('SP', 153, 154, 155, 156, 157, 158, 159, 160, 161, 162, 163, 164, 165, 166, 167)),
    'J': ('System configuration and applicability', addresses('SP', 4, 6, 7, 9, 222, 263, 264, 271, 428)),
    'K': ('Refrigeration diagnostics', addresses('MP', 8, 26, 58, 59, 104, 105)),
    'L': ('Protection settings — read-only', addresses('SP', 100, 101, 105, 106, 110, 111, 115, 116, 120, 121, 125, 126, 130, 131, 135, 136, 360, 361, 362, 363, 364, 365, 366)),
}


def address(entry):
    # Native catalogue unique IDs end in mp_### or sp_###, independent of rename.
    match = re.search(r'_(mp|sp)_(\d{3})$', str(entry.get('unique_id', '')))
    if match:
        return match[1].upper(), int(match[2])
    aliases = {"mkr1_flow_temperature": ("MP", 63), "mkr1_pump": ("MP", 65),
               "mkr1_curve_upper": ("SP", 209), "legionella_mode": ("SP", 360)}
    return next((a for key, a in aliases.items() if str(entry.get("unique_id", "")).endswith("_" + key)), None)


def devices(entries):
    result = defaultdict(list)
    for e in entries:
        if e.get('platform') == 'ha_heliotherm' and e.get('device_id') and e.get('entity_id', '').split('.')[0] in ('sensor', 'binary_sensor') and address(e):
            result[e['device_id']].append(e)
    return dict(result)


def select_device(entries, selector):
    candidates = devices(entries)
    if selector:
        candidates = {k: v for k, v in candidates.items() if k == selector or any(e['entity_id'].split('.',1)[1].startswith(selector+'_') for e in v)}
    if len(candidates) != 1:
        for k, v in candidates.items():
            print(f'{k}: {v[0]["entity_id"]} ({len(v)} catalogue entities)')
        raise ValueError(f'Expected one native device, found {len(candidates)}. Use --list-devices and --device DEVICE_ID.')
    return next(iter(candidates.values()))


def plan(entries, group):
    selected, issues = [], []
    for a in GROUPS[group][1]:
        matches = [e for e in entries if address(e) == a]
        if len(matches) != 1:
            issues.append(f'{a[0]} {a[1]}: {len(matches)} matches')
            continue
        e = matches[0]
        if e.get('disabled_by') not in (None, 'integration', 'user'):
            issues.append(f'{e["entity_id"]}: disabled by {e.get("disabled_by")}')
            continue
        selected.append(e)
    return selected, issues


def report(entries, group, verbose=True):
    selected, issues = plan(entries, group)
    pending = [e for e in selected if e.get('disabled_by') is not None]
    if verbose:
        for e in selected:
            print(f'{e["entity_id"]}: {e.get("disabled_by") or "already enabled"}')
    print(f'Group {group}: {len(selected)} matched, {len(selected)-len(pending)} already enabled, {len(pending)} to enable; {len(issues)} issues.')
    for issue in issues:
        print('  ISSUE:', issue)
    return selected, pending, issues


class API:
    def __init__(self, ws):
        self.ws, self.counter = ws, 0

    def receive(self):
        return json.loads(self.ws.recv())

    def send(self, data):
        self.ws.send(json.dumps(data))

    def authenticate(self, token):
        if self.receive().get('type') != 'auth_required':
            raise RuntimeError('Expected authentication challenge')
        self.send({'type': 'auth', 'access_token': token})
        if self.receive().get('type') != 'auth_ok':
            raise RuntimeError('Authentication failed')

    def request(self, kind, **kwargs):
        self.counter += 1
        self.send({'id': self.counter, 'type': kind, **kwargs})
        while True:
            msg = self.receive()
            if msg.get('id') == self.counter and msg.get('type') == 'result':
                if not msg.get('success'):
                    raise RuntimeError(f'HA rejected {kind}: {msg.get("error", {}).get("code", "unknown")}')
                return msg.get('result')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--url', default='ws://homeassistant:8123/api/websocket')
    p.add_argument('--device', help='HA device registry ID or entity ID prefix')
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument('--group', choices=sorted(GROUPS), type=str.upper)
    mode.add_argument('--list-groups', action='store_true')
    mode.add_argument('--list-devices', action='store_true')
    mode.add_argument('--status', action='store_true')
    p.add_argument('--apply', action='store_true')
    p.add_argument('--include-user-disabled', action='store_true', help='Permit enabling deliberately user-disabled entities')
    args = p.parse_args()
    if args.apply and not args.group:
        p.error('--apply requires --group')
    if args.list_groups:
        for k, (label, points) in GROUPS.items():
            print(f'{k}: {label} ({len(points)} parameters)')
        return
    url = urlsplit(args.url)
    if url.scheme not in ('ws', 'wss') or not url.hostname or url.username or url.password or url.query:
        p.error('Use a valid ws:// or wss:// URL without credentials or query string')
    if url.scheme == 'ws' and url.hostname not in ('homeassistant', 'localhost', '127.0.0.1', '::1'):
        p.error('Use wss:// for non-local hosts to protect the access token')
    from websocket import create_connection
    token = os.environ.get('HA_TOKEN') or getpass.getpass('HA administrator access token: ')
    ws = create_connection(args.url, timeout=30)
    try:
        api = API(ws)
        api.authenticate(token)
        entries = api.request('config/entity_registry/list')
        if args.list_devices:
            for k, v in devices(entries).items():
                print(f'{k}: {v[0]["entity_id"]} ({len(v)} catalogue entities)')
            return
        entries = select_device(entries, args.device)
        print('Selected device:', entries[0]['device_id'])
        if args.status:
            for group in GROUPS:
                report(entries, group, verbose=False)
            print('Read-only status. No changes made.')
            return
        selected, pending, issues = report(entries, args.group)
        if not args.apply:
            print('Preview only. No changes made.')
            return
        if issues:
            raise RuntimeError('Unresolved matches or restrictions; no updates made')
        if any(e.get('disabled_by') == 'user' for e in pending) and not args.include_user_disabled:
            raise RuntimeError('User-disabled entities selected; no updates made. Review before using --include-user-disabled.')
        if not pending:
            print('Nothing to change.')
            return
        if input('Enable these monitoring entities? Type YES: ') != 'YES':
            print('Cancelled. No changes made.')
            return
        # Recheck after confirmation, before issuing any update.
        fresh = {e['entity_id']: e for e in api.request('config/entity_registry/list')}
        for e in selected:
            current = fresh.get(e['entity_id'], {})
            if any(current.get(k) != e.get(k) for k in ('unique_id', 'device_id', 'platform', 'disabled_by')):
                raise RuntimeError('Registry changed since preview; no updates made. Rerun.')
        try:
            for e in pending:
                api.request('config/entity_registry/update', entity_id=e['entity_id'], disabled_by=None)
                print('Enabled:', e['entity_id'])
        except Exception:
            print('Update interrupted; some entities may already be enabled. Rerun preview.', file=sys.stderr)
            raise
        current = {e['entity_id']: e for e in api.request('config/entity_registry/list')}
        enabled = sum(current.get(e['entity_id'], {}).get('disabled_by', 'missing') is None for e in selected)
        print(f'Verified registry: {enabled}/{len(selected)} enabled. Check HA diagnostics after entity loading and polling.')
        if enabled != len(selected):
            raise RuntimeError('Registry verification incomplete')
    finally:
        ws.close()


if __name__ == '__main__':
    try:
        main()
    except Exception as exc:
        print(f'Error: {exc}', file=sys.stderr)
        sys.exit(1)
