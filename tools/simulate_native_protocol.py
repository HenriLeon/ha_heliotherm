"""Offline-only protocol model. Fixture checksum is NOT the native algorithm."""
from dataclasses import dataclass
from decimal import Decimal
import re
from time import monotonic
from simulate_bounded_transport import BoundedFixtureTransport, MemoryStream
from simulate_native_write import Outcome, Result, validate_candidate, validate_installation_candidate

NAMES = {69: 'HKR Soll_Raum', 71: 'HKR Aufheiztemp. (K)', 72: 'HKR Absenktemp. (K)'}
HEADER = bytes.fromhex('02 fd e0 d0 00 00')
WEAK = {bytes.fromhex('02 fd e0 d0 04 00'), bytes.fromhex('02 fd e0 d0 08 00')}


def fixture_frame(body, header=HEADER):
    payload = ('~' + body + ';\r\n').encode('ascii')
    prefix = header + bytes([len(payload)]) + payload
    return prefix + bytes([0 if header in WEAK else sum(prefix) % 256])


@dataclass(frozen=True)
class Response:
    value: Decimal
    lower: Decimal
    upper: Decimal
    strong: bool


def parse_frame(frame, number):
    if len(frame) < 8 or len(frame) > 263:
        raise ValueError('Invalid frame length')
    header, size = frame[:6], frame[6]
    if header not in {HEADER, *WEAK} or not size or len(frame) != size + 8:
        raise ValueError('Unsupported header or length')
    strong = header == HEADER
    if frame[-1] != (sum(frame[:-1]) % 256 if strong else 0):
        raise ValueError('Invalid fixture checksum')
    payload = frame[7:-1].decode('ascii')
    if not payload.startswith('~SP,') or not payload.endswith(';\r\n'):
        raise ValueError('Invalid response envelope')
    fields = {}
    for field in payload[4:-3].split(','):
        key, sep, value = field.partition('=')
        if not sep or not value or key in fields:
            raise ValueError('Malformed or duplicate field')
        fields[key] = value
    if set(fields) != {'NR','ID','NAME','LEN','TP','BIT','VAL','MAX','MIN','WR','US'}:
        raise ValueError('Unexpected or missing fields')
    if fields['NR'] != str(number) or fields['ID'] != str(number) or fields['NAME'] != NAMES[number]:
        raise ValueError('Identity mismatch')
    if fields['WR'] != '1' or fields['US'] != '1':
        raise ValueError('Controller flags not suitable for simulation')
    values = []
    for key in ('VAL','MIN','MAX'):
        if not re.fullmatch(r'-?[0-9]{1,6}(?:\.[0-9]{1,6})?', fields[key]):
            raise ValueError('Invalid numeric representation')
        values.append(validate_candidate('SP', number, Decimal(fields[key])))
    value, lower, upper = values
    if not lower <= value <= upper:
        raise ValueError('Inconsistent limits')
    return Response(value, lower, upper, strong)


class FixtureWire:
    """Finite scripted byte responses; no serial, socket or hardware methods."""
    def __init__(self, replies, *, short_at=None, fail_at=None):
        self.replies = list(replies)
        self.short_at = short_at
        self.fail_at = fail_at
        self.events = []
        self._bounded = None

    @classmethod
    def bounded(cls, chunks, *, clock=monotonic):
        wire = cls([])
        wire._bounded = BoundedFixtureTransport(MemoryStream(chunks), clock=clock)
        return wire

    def exchange(self, command, deadline, clock):
        if clock() >= deadline:
            raise TimeoutError('Deadline exceeded')
        self.events.append(command)
        index = len(self.events)
        if index == self.short_at or index == self.fail_at:
            raise IOError('Simulated short transmission or transport failure')
        if self._bounded is not None:
            number = int(command.split(',')[1].split('=')[1])
            def validate(raw):
                parse_frame(raw, number)
                return raw
            return self._bounded.exchange(command.encode('ascii'), timeout=deadline-clock(), validate=validate)
        reply = self.replies.pop(0)
        if clock() >= deadline:
            raise TimeoutError('Deadline exceeded')
        return reply


class ProtocolSimulation:
    def __init__(self, wire, *, approved=(), limits=None, clock=monotonic):
        if type(wire) is not FixtureWire:
            raise TypeError('Fixture transport only')
        self.wire, self.clock = wire, clock
        self.approved, self.limits = frozenset(approved), dict(limits or {})
        self.blocked = False

    def execute(self, number, value):
        old = requested = None
        deadline = self.clock() + 15
        address = ('SP', number)
        try:
            if self.blocked or address not in self.approved:
                raise PermissionError('Denied or reconciliation required')
            requested = validate_installation_candidate('SP', number, value, self.limits.get(address))
            command = f'SP,NR={number}'
            pre = parse_frame(self.wire.exchange(command, deadline, self.clock), number)
            if not pre.strong or not pre.lower <= requested <= pre.upper:
                raise ValueError('Unverified pre-read or outside controller limits')
            old = pre.value
        except Exception as exc:
            return Result(Outcome.REJECTED, old, requested, reason=type(exc).__name__)
        if old == requested:
            return Result(Outcome.UNCHANGED, old, requested, old)
        try:
            ack = parse_frame(self.wire.exchange(command + ',VAL=' + format(requested, 'f'), deadline, self.clock), number)
            back = parse_frame(self.wire.exchange(command, deadline, self.clock), number)
            if not back.strong or (pre.lower, pre.upper) != (ack.lower, ack.upper) or (pre.lower, pre.upper) != (back.lower, back.upper):
                raise ValueError('Unverified readback or changed limits')
            if ack.value != requested or back.value != requested:
                self.blocked = True
                return Result(Outcome.MISMATCH, old, requested, back.value)
        except Exception as exc:
            self.blocked = True
            return Result(Outcome.UNCERTAIN, old, requested, reason=type(exc).__name__)
        return Result(Outcome.CONFIRMED, old, requested, back.value)
