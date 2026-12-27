"""One reversible 15-minute transition at a time for non-circulation programmes."""
from copy import deepcopy
from secrets import token_hex
from time import monotonic
from functools import partial

from .native_schedules import _minutes

PROGRAMS = {0: 'Warmwasser', 2: 'Heizung', 3: 'Mischer 1', 4: 'Mischer 2'}
MIXERS = {3: 199, 4: 222}


def identity(snapshot):
    meta = snapshot['program']
    i = meta['index']
    if (type(i) is not int or i not in PROGRAMS or
            meta != dict(index=i, name=PROGRAMS[i], days=7, slots=7,
                         states=2 if i == 0 else 3, step_minutes=15)
            or [row['day'] for row in snapshot['week']] != list(range(7))):
        raise ValueError('Unverified programme')
    return i


def segments(slots):
    if [s['slot'] for s in slots] != list(range(7)):
        raise ValueError('Invalid day')
    last = 0
    count = 0
    for s in slots:
        a, b = _minutes(s['start']), _minutes(s['end'])
        if (s['state'] not in (0, 1) or a != last or b % 15
                or b < a or (a == b and a != 1440)):
            raise ValueError('Unsupported layout')
        count += int(b > a)
        last = b
    if last != 1440:
        raise ValueError('Incomplete day')
    return count


def options(slots):
    """Offer only transitions with a well-defined inverse. Preserve unused states."""
    count = segments(slots)
    result = []
    def add(key, pos, a, b, order):
        changed = deepcopy(slots)
        changed[pos:pos+2] = [dict(slot=pos, **a), dict(slot=pos+1, **b)]
        segments(changed)
        result.append((key, changed, order))

    def slot(start, end, state):
        return dict(start=start, end=end, state=state)

    if count == 1:
        state = slots[0]['state']
        if slots[1]['state'] == 1-state:
            add('first', 0, slot('00:00','00:15',1-state), slot('00:15','24:00',state), [0,1])
            add('last', 0, slot('00:00','23:45',state), slot('23:45','24:00',1-state), [0,1])
    for pos in range(count-1):
        left, right = slots[pos:pos+2]
        if left['state'] == right['state']:
            continue
        for delta in (-15, 15):
            point = _minutes(left['end']) + delta
            if _minutes(left['start']) < point < _minutes(right['end']):
                value = f'{point // 60:02d}:{point % 60:02d}'
                add(f'{pos}:{delta}', pos, slot(left['start'],value,left['state']),
                    slot(value,right['end'],right['state']),
                    [pos,pos+1] if delta < 0 else [pos+1,pos])
        if count == 2 and left['end'] in ('00:15','23:45'):
            active = right if left['end']=='00:15' else left
            add('merge', 0, slot('00:00','24:00',active['state']),
                slot('24:00','24:00',1-active['state']), [1,0])
    return result


def plan(before, day, key):
    identity(before)
    if type(day) is not int or day not in range(7):
        raise ValueError('Invalid day')
    for candidate, slots, order in options(before['week'][day]['entries']):
        if candidate == key:
            target = deepcopy(before)
            target['week'][day]['entries'] = slots
            return target, order
    raise ValueError('Invalid transition')


def offer(runtime, hub, actor, result):
    if 'week' not in result or result['program']['index'] == 1:
        return
    try:
        index = identity(result)
    except (ValueError, KeyError, TypeError):
        return
    if not isinstance(getattr(runtime, 'weekly_offers', None), dict):
        runtime.weekly_offers = {}
    runtime.weekly_offers.pop(index, None)
    mixer_type = None
    if index in MIXERS:
        key = next((p.key for p in hub.parameter_index.values()
                    if p.kind=='SP' and p.number==MIXERS[index]), None)
        mixer_type = hub.data.get(key) if key is not None else None
        if (type(mixer_type) not in (int, float)
                or mixer_type not in ((0, 1, 2) if index == 4 else (2,))):
            result['edit_blocked'] = 'mixer'
            return
        if index == 4 and mixer_type != 2:
            result['schedule_only'] = True
    choices = []
    for row in result['week']:
        day = row['day']
        try:
            moves = options(row['entries'])
        except ValueError:
            continue
        for key, slots, order in moves:
            choices.append(dict(day=day, move=key, slots=[slots[i] for i in sorted(order)]))
    if not choices:
        result['edit_blocked'] = 'layout'
        return
    token = token_hex(16)
    before = deepcopy({k:result[k] for k in ('program', 'week')})
    runtime.weekly_offers[index] = (actor, token, monotonic()+180, before, mixer_type)
    result.update(edit_token=token, choices=choices)


async def apply_change(runtime, actor, data):
    from .native_circulation import execute
    index = data['program']
    offers = getattr(runtime, 'weekly_offers', {})
    item = offers.get(index)
    if not item or item[:2] != (actor, data['edit_token']):
        return {'outcome':'stale'}
    del offers[index]
    _, _, expires, before, mixer_type = item
    if monotonic() >= expires or identity(before) != index:
        return {'outcome':'stale'}
    try:
        plan(before, data['day'], data['move'])
    except ValueError:
        return {'outcome':'refused'}
    try:
        return await runtime._worker.run(partial(execute,runtime,actor,before,data['day'],
                                                 data['move'],None,expires,mixer_type), start_timeout=2)
    except Exception:
        return {'outcome':'uncertain'}
