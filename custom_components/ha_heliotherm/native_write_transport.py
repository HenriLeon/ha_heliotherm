"""Conservative native write-path framing and bounded, already-open stream.

No connection/login factory is supplied by the HA runtime in this candidate.
Normal checksummed responses only; unknown/weak variants fail closed.
"""
from dataclasses import dataclass
from decimal import Decimal
from importlib.metadata import version
import re
import ipaddress
import socket
import threading
from time import monotonic

from .native_write_policy import validate_candidate, validate_dependency

NORMAL = bytes.fromhex('02 fd e0 d0 00 00')
# Recorded DI 3.1.5 identities; not claims of support on other firmware.
IDENTITIES = {69: ('HKR Soll_Raum', '1'), 71: ('HKR Aufheiztemp. (K)', '0'),
              72: ('HKR Absenktemp. (K)', '0'),
              76: ('HKR Heizgrenze', '0'),
              80: ('HKR RLT Soll_oHG (Heizkurve)', '1'),
              81: ('HKR RLT Soll_0 (Heizkurve)', '1'),
              82: ('HKR RLT Soll_uHG (Heizkurve)', '1'),
              83: ('WW Normaltemp.', '0'),
              200: ('MKR1 Soll_Raum','1'), 202: ('MKR1 Aufheiztemp. (K)','0'),
              203: ('MKR1 Absenktemp. (K)','0'), 223: ('MKR2 Soll_Raum','1'),
              225: ('MKR2 Aufheiztemp. (K)','0'), 226: ('MKR2 Absenktemp. (K)','0'),
              49: ('WW Zirk.Pumpe Sperrzeit (Sec)','0'), 85: ('WW Minimaltemp.', '0'),
              250: ('MKR1 Party RLT min.','0'), 251: ('MKR2 Party RLT min.','0'),
              13: ('Betriebsart','0'), 50: ('WW Zirk.Pumpe Nachl.Zeit (Sec)','0'),
              51: ('WW Zirk.Pumpe Schaltuhr','1'), 249: ('HKR Party RLT min.','0')}
# Exact DI 3.1.5 catalogue metadata. Dependency reads use their own allowlist.
DEPENDENCY_IDENTITIES = {79: ('HKR RLT_max', '0'),
                         85: ('WW Minimaltemp.', '0'),
                         347: ('WW Normaltemp_Gw_max', '0'),
                         199: ('MKR1 Aktiviert','0'), 222: ('MKR2 Aktiviert','0')}
INTEGER_METADATA = frozenset((13, 51, 76, 249, 250, 251, 347, 199, 222))
FIELDS = frozenset(('NR','ID','NAME','LEN','TP','BIT','VAL','MAX','MIN','WR','US'))


@dataclass(frozen=True)
class Response:
    value: Decimal
    lower: Decimal
    upper: Decimal


class NativeFrameCodec:
    """Use the pinned library's actual framing/checksum primitives.

    Callables are injectable for offline tests; no synthetic checksum fallback.
    """
    def __init__(self, create_request, checksum, correct_length):
        self._create = create_request
        self._checksum = checksum
        self._correct_length = correct_length

    @classmethod
    def from_installed(cls):
        from htheatpump import HtHeatpump
        if version('htheatpump') != '1.3.2':
            raise RuntimeError('Unverified native library version')
        rules = HtHeatpump.read_response.__globals__['RESPONSE_HEADER'][NORMAL]
        create = HtHeatpump.send_request.__globals__['create_request']
        return cls(create, rules['checksum'], rules['payload_len'])

    def request(self, number, value=None):
        if type(number) is not int or number not in IDENTITIES:
            raise ValueError('Unverified parameter address')
        command = f'SP,NR={number}'
        if value is not None:
            requested = validate_candidate('SP', number, value)
            command += ',VAL=' + format(requested, 'f')
        frame = self._create(command)
        if type(frame) not in (bytes, bytearray) or not 1 <= len(frame) <= 263:
            raise ValueError('Invalid native request frame')
        return bytes(frame)

    def _body(self, frame):
        if type(frame) is not bytes or not 8 <= len(frame) <= 263:
            raise ValueError('Invalid frame length')
        header, length = frame[:6], frame[6]
        if header != NORMAL or not length or len(frame) != length + 8:
            raise ValueError('Unsupported native response header or length')
        payload = frame[7:-1]
        if frame[-1] != self._checksum(header, self._correct_length(length), payload):
            raise ValueError('Invalid native checksum')
        body = payload.decode('ascii')
        if not body.startswith('~') or not body.endswith(';\r\n'):
            raise ValueError('Invalid response envelope')
        return body[1:-3]

    def session_request(self, command):
        if command not in ('LIN', 'LOUT'):
            raise ValueError('Unsupported session command')
        return bytes(self._create(command))

    def session_response(self, frame):
        # Stricter than library prefix regex; physical response not yet captured.
        if self._body(frame) != 'OK':
            raise ValueError('Unverified session acknowledgement')

    def _parameter_fields(self, frame):
        body = self._body(frame)
        if not body.startswith('SP,'):
            raise ValueError('Invalid response envelope')
        fields = {}
        for item in body[3:].split(','):
            key, sep, val = item.partition('=')
            if not sep or not val or key in fields:
                raise ValueError('Malformed response field')
            fields[key] = val
        return fields

    def firmware_request(self):
        """Read-only compatibility probe; not a write candidate."""
        frame = self._create('SP,NR=9')
        if type(frame) not in (bytes, bytearray) or not 1 <= len(frame) <= 263:
            raise ValueError('Invalid native request frame')
        return bytes(frame)

    def firmware_response(self, frame):
        """Match recorded SP9 metadata, not a unique physical identity.

        VAL semantics are unverified; require a bounded integer representation
        without interpreting it as an identity or authorization credential.
        """
        fields = self._parameter_fields(frame)
        expected = {'NR':'9', 'ID':'9', 'NAME':'3.1.5', 'LEN':'4',
                    'TP':'0', 'BIT':'0', 'MIN':'0', 'MAX':'0',
                    'WR':'0', 'US':'1'}
        if fields.keys() != FIELDS or any(fields[k] != v for k,v in expected.items()):
            raise ValueError('Unverified firmware compatibility')
        if not re.fullmatch(r'-?[0-9]{1,10}', fields['VAL']):
            raise ValueError('Invalid firmware value representation')
        return fields['NAME']

    def _checked_parameter(self, frame, number, identities, validate):
        if type(number) is not int or number not in identities:
            raise ValueError('Unverified parameter address')
        fields = self._parameter_fields(frame)
        name, bit = identities[number]
        length, value_type = ('2', '0') if number in (49, 50) else (('1', '0') if number in INTEGER_METADATA else ('4', '1'))
        expected = {'NR':str(number), 'ID':str(number), 'NAME':name,
                    'LEN':length, 'TP':value_type, 'BIT':bit, 'WR':'1', 'US':'1'}
        if fields.keys() != FIELDS or any(fields[k] != v for k,v in expected.items()):
            raise ValueError('Unverified response identity or metadata')
        values = []
        for key in ('VAL','MIN','MAX'):
            if not re.fullmatch(r'-?[0-9]{1,6}(?:\.[0-9]{1,6})?', fields[key]):
                raise ValueError('Invalid numeric representation')
            values.append(validate(number, Decimal(fields[key])))
        value, lower, upper = values
        if not lower <= value <= upper:
            raise ValueError('Inconsistent controller bounds')
        return Response(value, lower, upper)

    def response(self, frame, number):
        return self._checked_parameter(frame, number, IDENTITIES,
                                       lambda n, v: validate_candidate('SP', n, v))

    def dependency_request(self, number):
        if type(number) is not int or number not in DEPENDENCY_IDENTITIES:
            raise ValueError('Unverified read-only dependency address')
        frame = self._create(f'SP,NR={number}')
        if type(frame) not in (bytes, bytearray) or not 1 <= len(frame) <= 263:
            raise ValueError('Invalid native request frame')
        return bytes(frame)

    def dependency_response(self, frame, number):
        return self._checked_parameter(frame, number, DEPENDENCY_IDENTITIES, validate_dependency)


class BoundedNativeExchange:
    """Exclusive use of one already-open socket-like stream. No reconnect.

    Real socket send/recv timeouts are reduced to the remaining overall budget.
    A short send is never retried. Any failed exchange closes the stream.
    The owner must hold the polling-engine session for the entire transaction.
    """
    def __init__(self, stream, codec, *, clock=monotonic):
        self._stream, self._codec, self._clock = stream, codec, clock
        self._lock = threading.Lock()
        self.closed = False

    def _remaining(self, deadline):
        remaining = deadline - self._clock()
        # NaN also fails both comparisons.
        if not 0 < remaining <= 60:
            raise TimeoutError('Native transaction deadline invalid or expired')
        return remaining

    def _read_exact(self, size, deadline):
        data = bytearray()
        while len(data) < size:
            self._stream.settimeout(self._remaining(deadline))
            chunk = self._stream.recv(size - len(data))
            self._remaining(deadline)
            if type(chunk) is not bytes or not chunk or len(chunk) > size-len(data):
                raise IOError('Incomplete or invalid response fragment')
            data.extend(chunk)
        return bytes(data)

    def exchange(self, number, *, value=None, deadline):
        return self._exchange(lambda: self._codec.request(number, value),
                              lambda frame: self._codec.response(frame, number), deadline)

    def read_dependency(self, number, *, deadline):
        return self._exchange(lambda: self._codec.dependency_request(number),
                              lambda frame: self._codec.dependency_response(frame, number), deadline)

    def firmware(self, *, deadline):
        return self._exchange(self._codec.firmware_request,
                              self._codec.firmware_response, deadline)

    def session_command(self, command, *, deadline):
        return self._exchange(lambda: self._codec.session_request(command),
                              self._codec.session_response, deadline)

    def _exchange(self, build, parse, deadline):
        if not self._lock.acquire(blocking=False):
            raise RuntimeError('Concurrent stream use')
        try:
            if self.closed:
                raise IOError('Native stream quarantined')
            try:
                request = build()
                self._stream.settimeout(self._remaining(deadline))
                count = self._stream.send(request)  # exactly one send invocation
                self._remaining(deadline)
                if count != len(request):
                    raise IOError('Short native request transmission')
                prefix = self._read_exact(7, deadline)
                if prefix[:6] != NORMAL or not prefix[6]:
                    raise ValueError('Unsupported native response header or length')
                frame = prefix + self._read_exact(prefix[6]+1, deadline)
                result = parse(frame)
                self._remaining(deadline)
                return result
            except BaseException:
                self._close()
                raise
        finally:
            self._lock.release()

    def _close(self):
        if not self.closed:
            self.closed = True
            try:
                self._stream.close()
            except OSError:
                pass  # permanently quarantine even if close fails

    def close(self):
        with self._lock:
            self._close()


class BoundedNativeSession:
    """Single-use login/parameter/logout lifecycle on an already-open exchange.

    No connection factory, reconnect or implicit retry. Caller owns the engine
    lock. Explicit finish is required; close only aborts the stream.
    """
    def __init__(self, exchange, deadline):
        if type(exchange) is not BoundedNativeExchange:
            raise TypeError('Expected bounded exchange')
        self._exchange = exchange
        self._deadline = deadline
        self._state = 'new'
        self._lock = threading.Lock()

    def login(self):
        with self._lock:
            if self._state != 'new':
                raise RuntimeError('Session already used')
            try:
                self._exchange.session_command('LIN', deadline=self._deadline)
                self._state = 'active'
            except BaseException:
                self._state = 'closed'
                self._exchange.close()
                raise

    def exchange(self, number, *, value=None):
        with self._lock:
            if self._state != 'active':
                raise RuntimeError('No active native session')
            try:
                return self._exchange.exchange(number, value=value, deadline=self._deadline)
            except BaseException:
                self._state = 'closed'
                self._exchange.close()
                raise

    def read_dependency(self, number):
        with self._lock:
            if self._state != 'active':
                raise RuntimeError('No active native session')
            try:
                return self._exchange.read_dependency(number, deadline=self._deadline)
            except BaseException:
                self._state = 'closed'
                self._exchange.close()
                raise

    def firmware(self):
        """Offline compatibility primitive; no physical identity assertion."""
        with self._lock:
            if self._state != 'active':
                raise RuntimeError('No active native session')
            try:
                return self._exchange.firmware(deadline=self._deadline)
            except BaseException:
                self._state = 'closed'
                self._exchange.close()
                raise

    def finish(self):
        with self._lock:
            if self._state != 'active':
                raise RuntimeError('No active native session')
            try:
                self._exchange.session_command('LOUT', deadline=self._deadline)
            finally:
                self._state = 'closed'
                self._exchange.close()

    def close(self):
        with self._lock:
            self._state = 'closed'
            self._exchange.close()


def open_bounded_session(host, port, codec, deadline, *, clock=monotonic):
    """One numeric-IP connection attempt; returns an unlogged session.

    Not wired to HA. DNS resolution and automatic reconnect are excluded.
    Caller must already own the shared polling-engine lock.
    """
    if type(host) is not str or '%' in host or type(port) is not int or not 1 <= port <= 65535:
        raise ValueError('Invalid native endpoint')
    address = ipaddress.ip_address(host)
    def remaining():
        seconds = deadline - clock()
        if not 0 < seconds <= 60:
            raise TimeoutError('Native connection deadline expired or invalid')
        return seconds
    remaining()
    stream = socket.socket(socket.AF_INET if address.version == 4 else socket.AF_INET6, socket.SOCK_STREAM)
    try:
        stream.settimeout(remaining())
        stream.connect((str(address), port))
        remaining()
        return BoundedNativeSession(BoundedNativeExchange(stream, codec, clock=clock), deadline)
    except BaseException:
        try:
            stream.close()
        except OSError:
            pass
        raise
