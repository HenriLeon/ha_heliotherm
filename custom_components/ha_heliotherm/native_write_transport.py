"""Conservative native write-path framing and bounded, already-open stream.

No connection/login factory is supplied by the HA runtime in this candidate.
Normal checksummed responses only; unknown/weak variants fail closed.
"""
from dataclasses import dataclass
from decimal import Decimal
from importlib.metadata import version
import re
import threading
from time import monotonic

from .native_write_policy import validate_candidate

NORMAL = bytes.fromhex('02 fd e0 d0 00 00')
# Recorded DI 3.1.5 identities; not claims of support on other firmware.
IDENTITIES = {69: ('HKR Soll_Raum', '1'), 71: ('HKR Aufheiztemp. (K)', '0'),
              72: ('HKR Absenktemp. (K)', '0')}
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

    def response(self, frame, number):
        if type(number) is not int or number not in IDENTITIES:
            raise ValueError('Unverified parameter address')
        if type(frame) is not bytes or not 8 <= len(frame) <= 263:
            raise ValueError('Invalid frame length')
        header, length = frame[:6], frame[6]
        if header != NORMAL or not length or len(frame) != length + 8:
            raise ValueError('Unsupported native response header or length')
        payload = frame[7:-1]
        if frame[-1] != self._checksum(header, self._correct_length(length), payload):
            raise ValueError('Invalid native checksum')
        body = payload.decode('ascii')
        if not body.startswith('~SP,') or not body.endswith(';\r\n'):
            raise ValueError('Invalid response envelope')
        fields = {}
        for item in body[4:-3].split(','):
            key, sep, val = item.partition('=')
            if not sep or not val or key in fields:
                raise ValueError('Malformed response field')
            fields[key] = val
        name, bit = IDENTITIES[number]
        if fields.keys() != FIELDS or any(fields[k] != v for k,v in {
            'NR': str(number), 'ID': str(number), 'NAME': name,
            'LEN':'4', 'TP':'1', 'BIT':bit, 'WR':'1', 'US':'1'}.items()):
            raise ValueError('Unverified response identity or metadata')
        values = []
        for key in ('VAL','MIN','MAX'):
            if not re.fullmatch(r'-?[0-9]{1,6}(?:\.[0-9]{1,6})?', fields[key]):
                raise ValueError('Invalid numeric representation')
            values.append(validate_candidate('SP', number, Decimal(fields[key])))
        value, lower, upper = values
        if not lower <= value <= upper:
            raise ValueError('Inconsistent controller bounds')
        return Response(value, lower, upper)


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
        if not self._lock.acquire(blocking=False):
            raise RuntimeError('Concurrent stream use')
        try:
            if self.closed:
                raise IOError('Native stream quarantined')
            try:
                request = self._codec.request(number, value)
                self._stream.settimeout(self._remaining(deadline))
                count = self._stream.send(request)  # exactly one send invocation
                self._remaining(deadline)
                if count != len(request):
                    raise IOError('Short native request transmission')
                prefix = self._read_exact(7, deadline)
                if prefix[:6] != NORMAL or not prefix[6]:
                    raise ValueError('Unsupported native response header or length')
                frame = prefix + self._read_exact(prefix[6]+1, deadline)
                result = self._codec.response(frame, number)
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
