"""Read-only, on-demand Zeitprogramme. No scheduled traffic or persistent cache."""
import asyncio
from datetime import datetime, timezone
import re
import time


def _fields(frame, expected):
    tag, *parts = frame.split(",")
    if tag != expected:
        raise ValueError("Unexpected schedule reply")
    result = {}
    for part in parts:
        key, sep, value = part.partition("=")
        if not sep or not key or key in result:
            raise ValueError("Invalid schedule field")
        result[key] = value
    return result


def _number(fields, key, low, high):
    raw = fields.get(key, "")
    if not re.fullmatch(r"[0-9]{1,3}", raw) or not low <= int(raw) <= high:
        raise ValueError("Unsupported schedule metadata")
    return int(raw)


def _minutes(raw):
    if not re.fullmatch(r"(?:[01]?[0-9]|2[0-3]):[0-5]?[0-9]|24:00", raw):
        raise ValueError("Invalid schedule time")
    h, m = map(int, raw.split(":"))
    return h * 60 + m


def _read(hp, selected, deadline):
    def check():
        if time.monotonic() >= deadline:
            raise TimeoutError("Schedule read budget expired")

    check()
    hp.send_request("PRL")
    count = _number(_fields("list," + hp.read_response(), "list"), "SUM", 0, 16)
    programs = []
    for idx in range(count):
        check()
        fields = _fields(hp.read_response(), f"PRI{idx}")
        name = fields.get("NAME", "").strip()
        if not name or len(name) > 64 or not name.isprintable():
            raise ValueError("Invalid schedule name")
        programs.append(dict(index=idx, name=name, days=_number(fields, "NOD", 1, 7),
                             slots=_number(fields, "EAD", 1, 24),
                             states=_number(fields, "NOS", 1, 32),
                             step_minutes=_number(fields, "STE", 1, 255)))
    if selected is None:
        return {"programs": programs}
    if type(selected) is not int or not 0 <= selected < count:
        raise ValueError("Unknown program")
    program = programs[selected]
    if program["days"] != 7 or program["slots"] > 7:
        raise ValueError("Unsupported weekly layout")
    week = []
    for day in range(7):
        slots = []
        for slot in range(program["slots"]):
            check()
            hp.send_request(f"PRE,PR={selected},DAY={day},EV={slot}")
            fields = _fields(hp.read_response(), "PRE")
            for key, expected in (("PR", selected), ("DAY", day), ("EV", slot)):
                _number(fields, key, expected, expected)
            state = _number(fields, "ST", 0, program["states"] - 1)
            start, end = fields.get("BEG", ""), fields.get("END", "")
            if _minutes(start) > _minutes(end):
                raise ValueError("Reversed schedule period")
            slots.append(dict(slot=slot, start=start, end=end, state=state))
        week.append(dict(day=day, entries=slots))
    return {"program": program, "week": week}


def read_schedule(engine, selected):
    with engine.exclusive_session() as acquired:
        if not acquired:
            raise RuntimeError("Busy")
        deadline = time.monotonic() + 6
        hp = engine._factory(min(3, engine.settings.timeout))
        try:
            hp.open_connection()
            hp.login()
            result = _read(hp, selected, deadline)
            hp.logout()
            return dict(result, captured_at=datetime.now(timezone.utc).isoformat())
        finally:
            hp.close_connection()


async def snapshot(hub, selected):
    """Keep the worker tracked during cancellation and unload."""
    if (getattr(hub, "_schedule_task", None) is not None or hub._closed or not hub.available or hub.diagnostics["poll_status"] != "success"
            or (hub._active_task is not None and not hub._active_task.done())):
        raise RuntimeError("Hub busy or unavailable")

    async def worker():
        return await hub._hass.async_add_executor_job(read_schedule, hub._engine, selected)

    task = asyncio.create_task(worker())
    hub._schedule_task = task

    def finished(done):
        hub._schedule_task = None
        if not done.cancelled():
            done.exception()

    task.add_done_callback(finished)
    return await asyncio.shield(task)
