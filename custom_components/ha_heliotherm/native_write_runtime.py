"""Runtime lifecycle and reserved transaction core; no live write session factory.

HA requests unconditionally deny before communication or journal mutation.
The internal transaction core is exercised with offline streams only.
"""
import asyncio
import re
from time import monotonic

from .native_write_policy import authorize_write, validate_installation_candidate
from .native_write_journal import RuntimeJournal, endpoint_binding, Outcome, Result, unknown_snapshot
from .native_write_transport import BoundedNativeExchange


def _execute_candidate(engine, journal, session_factory, number, value, limits, *, clock=monotonic):
    """Internal acceptance-test core, NOT a public authorization boundary.

    A future approved runtime caller must authorize before reaching this core.
    No live session factory or call path from HA exists in this candidate.
    """
    requested = validate_installation_candidate('SP', number, value, limits)
    with engine.exclusive_session() as acquired:
        if not acquired:
            raise RuntimeError('Communication occupied')
        deadline = clock()+15
        def operation():
            session = old = None
            attempted = False
            try:
                if clock() >= deadline:
                    raise TimeoutError('Expired before session')
                session = session_factory(deadline)
                if type(session) is not BoundedNativeExchange:
                    raise TypeError('Expected bounded native exchange')
                pre = session.exchange(number, deadline=deadline)
                old = pre.value
                if not pre.lower <= requested <= pre.upper:
                    raise ValueError('Outside controller limits')
                if old == requested:
                    return Result(Outcome.UNCHANGED,old,requested,old)
                # Conservative: anything after this point can be uncertain.
                attempted = True
                ack = session.exchange(number,value=requested,deadline=deadline)
                back = session.exchange(number,deadline=deadline)
                if (pre.lower,pre.upper) != (ack.lower,ack.upper) or (pre.lower,pre.upper) != (back.lower,back.upper):
                    raise ValueError('Controller limits changed')
                if ack.value != requested or back.value != requested:
                    return Result(Outcome.MISMATCH,old,requested,back.value)
                return Result(Outcome.CONFIRMED,old,requested,back.value)
            except Exception as exc:
                return Result(Outcome.UNCERTAIN if attempted else Outcome.REJECTED,old,requested,reason=type(exc).__name__)
            finally:
                if type(session) is BoundedNativeExchange:
                    session.close()
        return journal.execute_reserved(number,requested,operation)


class NativeWriteRuntime:
    """HA-facing disabled service and read-only journal snapshot lifecycle."""
    def __init__(self, hass, journal):
        self._hass, self._journal = hass, journal
        self._active = None
        self._closed = False
        self.diagnostics = unknown_snapshot('not_checked')

    @classmethod
    def create(cls,hass,entry_id,host,port):
        if not isinstance(entry_id,str) or not re.fullmatch(r'[A-Za-z0-9_-]{1,80}',entry_id):
            raise ValueError('Invalid entry identifier')
        path = hass.config.path('.storage',f'ha_heliotherm_native_write_{entry_id}.sqlite3')
        return cls(hass,RuntimeJournal(path,endpoint_binding(entry_id,host,port)))

    async def async_request_change(self, number, value):
        # This is the only HA-facing write request method. Staging is not approval.
        authorize_write('SP',number,value)
        raise PermissionError('Physical native write transport is not connected')

    async def _refresh(self):
        try:
            try:
                self.diagnostics = await self._hass.async_add_executor_job(self._journal.snapshot)
            except Exception:
                self.diagnostics = unknown_snapshot("unavailable")
            return dict(self.diagnostics)
        finally:
            self._active = None

    @staticmethod
    def _consume(task):
        if not task.cancelled():
            task.exception()

    async def async_diagnostics(self):
        if self._closed:
            return unknown_snapshot('closed')
        if self._active is None or self._active.done():
            self._active = asyncio.create_task(self._refresh())
            self._active.add_done_callback(self._consume)
        return await asyncio.shield(self._active)

    async def async_shutdown(self):
        self._closed = True
        if self._active is not None:
            await asyncio.shield(self._active)
