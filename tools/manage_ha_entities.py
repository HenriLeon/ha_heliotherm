"""Preview or enable selected HaHeliotherm monitoring entities via HA WebSocket."""
import argparse
import getpass
import json
import os
import re
import sys
from websocket import create_connection

GROUPS = {
    'C': (71, 72, 73, 74, 75, 76, 77, 78, 79),
    'D': (199, 200, 205, 206, 207, 208, 209, 210, 211, 213, 214, 221),
}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--url', default='ws://homeassistant:8123/api/websocket')
    p.add_argument('--device', default='garage_bswneo12', help='Entity ID device prefix')
    p.add_argument('--group', choices=sorted(GROUPS), default='C')
    p.add_argument('--apply', action='store_true')
    args = p.parse_args()
    token = os.environ.get('HA_TOKEN') or getpass.getpass('HA administrator access token: ')
    ws = create_connection(args.url, timeout=30)
    try:
        def receive():
            return json.loads(ws.recv())
        def send(data):
            ws.send(json.dumps(data))
        if receive().get('type') != 'auth_required':
            raise RuntimeError('Expected authentication challenge')
        send({'type':'auth','access_token':token})
        if receive().get('type') != 'auth_ok':
            raise RuntimeError('Authentication failed')
        counter = 0
        def request(kind, **kwargs):
            nonlocal counter
            counter += 1
            send({'id':counter,'type':kind,**kwargs})
            while True:
                msg = receive()
                if msg.get('id') == counter and msg.get('type') == 'result':
                    if not msg.get('success'):
                        raise RuntimeError(str(msg.get('error')))
                    return msg.get('result')
        entries = request('config/entity_registry/list')
        selected = []
        for address in GROUPS[args.group]:
            matches = [e for e in entries if e.get('platform') == 'ha_heliotherm' and e['entity_id'].startswith('sensor.'+args.device+'_') and re.search(r'_sp_'+str(address)+r'$',e['entity_id'])]
            if len(matches) != 1:
                raise RuntimeError(f'SP {address}: expected exactly one matching entity, found {len(matches)}; no updates made')
            e = matches[0]
            if e.get('disabled_by') not in (None, 'integration', 'user'):
                raise RuntimeError(f"{e['entity_id']}: disabled by {e.get('disabled_by')}; no updates made")
            selected.append(e)
        for e in selected:
            print(f"{e['entity_id']}: {e.get('disabled_by') or 'already enabled'}")
        pending = sum(e.get('disabled_by') is not None for e in selected)
        print(f'Group {args.group}: {len(selected)} matched, {len(selected)-pending} already enabled, {pending} to enable.')
        if not args.apply:
            print('Preview only. No changes made. Use --apply to enable these entities.')
            return
        if not pending:
            print('Nothing to change.')
            return
        if input('Enable these monitoring entities? Type YES: ') != 'YES':
            print('Cancelled. No changes made.')
            return
        for e in selected:
            if e.get('disabled_by') is not None:
                request('config/entity_registry/update', entity_id=e['entity_id'], disabled_by=None)
                print('Enabled:',e['entity_id'])
        current = {e['entity_id']:e for e in request('config/entity_registry/list')}
        enabled = sum(current.get(e['entity_id'],{}).get('disabled_by','missing') is None for e in selected)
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
