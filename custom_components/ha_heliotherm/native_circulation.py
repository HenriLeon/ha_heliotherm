"""Circulation rules and shared weekly transaction. Never retransmit a write."""
from . import native_weekly
from copy import deepcopy
from datetime import datetime, timezone
from functools import partial
import json
import os
import re
from secrets import token_hex
from time import monotonic

from .native_schedules import _fields, _minutes, _read
from .native_write_transport import NativeFrameCodec, NORMAL, open_bounded_session


def window(snapshot, day):
    if snapshot['program'] != dict(index=1, name='Zirkulationspumpe', days=7,
                                   slots=7, states=2, step_minutes=15):
        raise ValueError('Unsupported programme')
    week = snapshot['week']
    if type(day) is not int or day not in range(7) or len(week) != 7:
        raise ValueError('Invalid day')
    for i, row in enumerate(week):
        slots = row['entries']
        if (row['day'] != i or [s['slot'] for s in slots] != list(range(7))
                or [s['state'] for s in slots] != [0, 1, 0, 0, 0, 0, 0]):
            raise ValueError('Unsupported schedule')
        last = 0
        for j, slot in enumerate(slots):
            a, b = _minutes(slot['start']), _minutes(slot['end'])
            if a != last or b % 15 or (j < 3 and b <= a) or (j >= 2 and b != 1440):
                raise ValueError('Discontinuous or unsupported day')
            last = b
    active = week[day]['entries'][1]
    return active['start'], active['end']


def plan(before, day, edge, delta):
    if edge not in ('start', 'end') or type(delta) is not int or delta not in (-15, 15):
        raise ValueError('Invalid adjustment')
    start, end = window(before, day)
    boundary = 1 if edge == 'start' else 2
    minute = _minutes(start if boundary == 1 else end) + delta
    value = f'{minute // 60:02d}:{minute % 60:02d}'
    target = deepcopy(before)
    slots = target['week'][day]['entries']
    slots[boundary-1]['end'] = slots[boundary]['start'] = value
    window(target, day)
    # Shorten first to avoid overlapping intervals if interrupted.
    order = [boundary-1, boundary] if delta < 0 else [boundary, boundary-1]
    return target, order


class Channel:
    """Strict framing for the multi-response PRL and individual PRE records."""
    def __init__(self, session):
        self.program = 1
        self.io = session._exchange
        self.deadline = session._deadline

    def send_request(self, command):
        if self.program not in range(5) or (command != 'PRL' and not re.fullmatch(
                rf'PRE,PR={self.program},DAY=[0-6],EV=[0-6]', command)):
            raise ValueError('Unexpected schedule query')
        self._send(command)

    def _send(self, command):
        io = self.io
        packet = io._codec._create(command)
        io._stream.settimeout(io._remaining(self.deadline))
        if io._stream.send(packet) != len(packet):
            raise IOError('Short schedule send')

    def read_response(self):
        prefix = self.io._read_exact(7, self.deadline)
        if prefix[:6] != NORMAL or not prefix[6]:
            raise ValueError('Invalid schedule frame')
        return self.io._codec._body(prefix + self.io._read_exact(prefix[6]+1, self.deadline))

    def write(self, day, slot):
        idx = slot['slot']
        state, start, end = slot['state'], slot['start'], slot['end']
        command = f'PRE,PR={self.program},DAY={day},EV={idx},ST={state},BEG={start},END={end}'
        if (self.program == 1 and idx not in range(3)) or not re.fullmatch(
                r'PRE,PR=[0-4],DAY=[0-6],EV=[0-6],ST=[01],BEG=\d\d:\d\d,END=\d\d:\d\d', command):
            raise ValueError('Invalid circulation command')
        self._send(command)
        if _fields(self.read_response(), 'PRE') != _fields(command, 'PRE'):
            raise IOError('Unexpected schedule acknowledgement')


def _marker(runtime):
    return runtime._journal.path.with_suffix('.circulation.pending')


def _reserve(path, record):
    fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    with os.fdopen(fd, 'w', encoding='utf8') as file:
        json.dump(record, file)
        file.flush()
        os.fsync(file.fileno())
    if os.name == 'posix':
        directory = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)


def enabled(session, index, mixer_type):
    if index == 1:
        return session.exchange(51).value == 1
    if index in native_weekly.MIXERS:
        # A stored Mischer 2 programme may exist without an active circuit.
        # Bind the preview to the actual configuration across both reads.
        allowed = (0, 1, 2) if index == 4 else (2,)
        return (type(mixer_type) in (int, float) and mixer_type in allowed
                and session.read_dependency(native_weekly.MIXERS[index]).value == mixer_type)
    return index in (0, 2)


def execute(runtime, actor, before, day, edge, delta, expires, mixer_type=None):
    if delta is None:
        target, order = native_weekly.plan(before, day, edge)
    else:
        target, order = plan(before, day, edge, delta)
    index = target['program']['index']
    marker = _marker(runtime)
    with runtime._engine.exclusive_session() as acquired:
        if not acquired or runtime._closed or monotonic() >= expires:
            return {'outcome': 'refused'}
        if os.path.lexists(marker):
            return {'outcome': 'blocked'}
        journal = runtime._journal.snapshot()
        if journal.get('journal_health') != 'available' or journal.get('transaction_state') != 'clear':
            return {'outcome': 'refused'}
        _, host, port = runtime._supervised_endpoint
        deadline = monotonic() + 13
        session = open_bounded_session(host, int(port), NativeFrameCodec.from_installed(), deadline)
        try:
            session.login()
            session.firmware()
            channel = Channel(session)
            channel.program = index
            current = _read(channel, index, deadline)
            if current != before or not enabled(session, index, mixer_type):
                session.finish()
                return {'outcome': 'stale'}
            if runtime._closed or monotonic() >= min(expires, deadline-8):
                session.finish()
                return {'outcome': 'refused'}
            _reserve(marker, dict(actor=actor, binding=runtime._journal.binding,
                                  time=datetime.now(timezone.utc).isoformat(),
                                  before=before, target=target, day=day))
            for idx in order:
                channel.write(day, target['week'][day]['entries'][idx])
            actual = _read(channel, index, deadline)
            if actual != target or not enabled(session, index, mixer_type):
                raise IOError('Week verification failed')
            session.finish()
            suffix = '.confirmed' if index == 1 else f'.program{index}.confirmed'
            os.replace(marker, marker.with_suffix(suffix))
            return dict(outcome='confirmed', **actual, captured_at=datetime.now(timezone.utc).isoformat())
        finally:
            session.close()


def offer(runtime, actor, result):
    if result.get('program', {}).get('name') != 'Zirkulationspumpe':
        return
    runtime.circulation_offer = None
    try:
        window(result, 0)
    except (ValueError, KeyError, TypeError):
        return
    token = token_hex(16)
    before = deepcopy({k:result[k] for k in ('program', 'week')})
    runtime.circulation_offer = (actor, token, monotonic()+180, before)
    result['edit_token'] = token


async def apply_change(runtime, actor, data):
    offer_data = getattr(runtime, 'circulation_offer', None)
    if not offer_data or offer_data[:2] != (actor, data['edit_token']):
        return {'outcome': 'stale'}
    runtime.circulation_offer = None
    _, _, expires, before = offer_data
    if monotonic() >= expires:
        return {'outcome': 'stale'}
    operation = partial(execute, runtime, actor, before, data['day'], data['edge'],
                        data['delta'], expires)
    try:
        return await runtime._worker.run(operation, start_timeout=2)
    except Exception:
        return {'outcome': 'uncertain'}
