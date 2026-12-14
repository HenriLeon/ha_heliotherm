"""Standalone diagnostic; exclusive serial access mandatory. Never sends setters."""
import argparse
import getpass
import re
from datetime import datetime, timezone
from importlib.metadata import version
import ipaddress
import json
from pathlib import Path
import socket
from time import monotonic

COMMANDS = ('LIN', 'SP,NR=9', 'SP,NR=69', 'SP,NR=9', 'LOUT')
IDENTITY_COMMANDS = ('LIN', 'SP,NR=3', 'SP,NR=9', 'SP,NR=69', 'SP,NR=9', 'SP,NR=3', 'LOUT')
NORMAL = bytes.fromhex('02 fd e0 d0 00 00')


def capture(stream, encode, emit, *, clock=monotonic, expected_identity=None):
    """Fixed commands, bounded capture; unknown framing aborts without retry."""
    deadline = clock() + 15
    def remaining():
        seconds = deadline - clock()
        if not 0 < seconds <= 15:
            raise TimeoutError('Capture deadline exceeded')
        return seconds

    if expected_identity is not None and (type(expected_identity) is not int or not 1 <= expected_identity <= 2147483647):
        raise ValueError('Invalid expected installation identifier')
    commands = IDENTITY_COMMANDS if expected_identity is not None else COMMANDS
    for command in commands:
        request = bytes(encode(command))
        if not 1 <= len(request) <= 263:
            raise ValueError('Invalid request length')
        received = bytearray()
        sent = None
        started = clock()
        def read_exact(size):
            data = bytearray()
            while len(data) < size:
                stream.settimeout(remaining())
                chunk = stream.recv(size - len(data))
                if not chunk:
                    raise IOError('Incomplete response')
                received.extend(chunk)
                data.extend(chunk)
                remaining()
            return bytes(data)
        try:
            stream.settimeout(remaining())
            sent = stream.send(request)
            if sent != len(request):
                raise IOError('Short send')
            prefix = read_exact(7)
            if prefix[:6] != NORMAL or not prefix[6]:
                raise ValueError('Unknown or weak response header')
            read_exact(prefix[6] + 1)
            from htheatpump import HtHeatpump
            rules = HtHeatpump.read_response.__globals__['RESPONSE_HEADER'][NORMAL]
            payload = bytes(received[7:-1])
            if received[-1] != rules['checksum'](NORMAL, rules['payload_len'](prefix[6]), payload):
                raise ValueError('Checksum mismatch')
            body = payload.decode('ascii')
            if not body.startswith('~') or not body.endswith(';\r\n'):
                raise ValueError('Invalid response envelope')
            body = body[1:-3]
            if command in ('LIN', 'LOUT'):
                if body != 'OK':
                    raise ValueError('Unexpected session acknowledgement')
            else:
                number = command.split('=')[1]
                fields = {}
                parts = body.split(',')
                if parts[0] != 'SP':
                    raise ValueError('Unexpected response type')
                for part in parts[1:]:
                    key, sep, value = part.partition('=')
                    if not sep or not value or key in fields:
                        raise ValueError('Malformed response fields')
                    fields[key] = value
                if fields.get('NR') != number or fields.get('ID') != number:
                    raise ValueError('Unexpected parameter identity')
                if number == '3':
                    metadata = dict(NAME='Liegenschaft', LEN='4', TP='0', BIT='0',
                                    MIN='0', MAX='2147483647', WR='1', US='1')
                    if any(fields.get(k) != v for k, v in metadata.items()):
                        raise ValueError('Unexpected installation identifier metadata')
                    value = fields.get('VAL', '')
                    if not re.fullmatch(r'[0-9]{1,10}', value):
                        raise ValueError('Invalid installation identifier')
                    if int(value) != expected_identity:
                        raise ValueError('Installation identifier mismatch')
            remaining()
        except BaseException as exc:
            emit(dict(command=command, tx=request.hex(), sent=sent,
                      rx=None if expected_identity is not None else received.hex(), elapsed_ms=round((clock()-started)*1000,3),
                      error=type(exc).__name__))
            raise
        if expected_identity is not None:
            # Never persist raw replies in identity mode, even for other addresses:
            # a desynchronised reply might contain the installation identifier.
            emit(dict(command=command, validated=True,
                      identity_match=True if command == 'SP,NR=3' else None,
                      elapsed_ms=round((clock()-started)*1000,3)))
        else:
            emit(dict(command=command, tx=request.hex(), sent=sent,
                      rx=received.hex(), body=body,
                      elapsed_ms=round((clock()-started)*1000,3)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('host', help='Numeric gateway IP')
    parser.add_argument('--port', type=int, default=502)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--exclusive-access-confirmed', action='store_true')
    parser.add_argument('--verify-installation', action='store_true', help='Compare SP3 privately against a known physical identifier')
    args = parser.parse_args()
    if not args.exclusive_access_confirmed:
        parser.error('Disable HA native polling, Brainhack and all other clients first')
    address = ipaddress.ip_address(args.host)
    if '%' in args.host or not 1 <= args.port <= 65535:
        parser.error('Invalid endpoint')
    if version('htheatpump') != '1.3.2':
        raise RuntimeError('Expected htheatpump 1.3.2')
    from htheatpump import HtHeatpump
    encode = HtHeatpump.send_request.__globals__['create_request']
    expected_identity = None
    if args.verify_installation:
        entered = getpass.getpass('Physical Liegenschaft ID (not echoed): ')
        if not re.fullmatch(r'[0-9]{1,10}', entered) or not 1 <= int(entered) <= 2147483647:
            parser.error('Expected a nonzero numeric installation identifier')
        expected_identity = int(entered)
    with args.output.open('x', encoding='utf-8') as output:
        def emit(record):
            output.write(json.dumps(record, ensure_ascii=True) + '\n')
            output.flush()
        emit(dict(timestamp=datetime.now(timezone.utc).isoformat(),
                  library='htheatpump 1.3.2', mode='read-only-identity' if args.verify_installation else 'read-only'))
        with socket.socket(socket.AF_INET if address.version == 4 else socket.AF_INET6, socket.SOCK_STREAM) as stream:
            stream.settimeout(5)
            stream.connect((str(address), args.port))
            capture(stream, encode, emit, expected_identity=expected_identity)
        emit(dict(status='complete'))
    print('Capture complete:', args.output)


if __name__ == '__main__':
    main()
