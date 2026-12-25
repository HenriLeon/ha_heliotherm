"""Runtime transaction/session and maintenance lifecycle, still default-deny.

HA administrative journal actions are registered separately; no live write/reconciliation session factory is connected.
Internal session operations are exercised only with offline/local fixtures.
"""
import asyncio
from functools import partial
from contextlib import nullcontext
import re
from time import monotonic

from .native_write_policy import (authorize_write, validate_installation_candidate,
    EXTENDED_TRIAL, CURVE_NUMBERS, validate_trial_limits, validate_trial_transition, MIXER_DEPENDENCY)
from .native_write_journal import (RuntimeJournal, endpoint_binding, Outcome, Result,
                                   unknown_snapshot, validate_actor)
from .native_write_transport import BoundedNativeSession, NativeFrameCodec, open_bounded_session
from .native_control_preview import staged_configuration, customer_limits, NUMBERS
from .native_write_policy import LIVE_TRIAL_NUMBERS


def _read_trial_dependencies(session, number):
    """Same-session fresh reads only. Specialist dependencies have no setter."""
    if number in CURVE_NUMBERS:
        result = {n: session.exchange(n) for n in CURVE_NUMBERS if n != number}
        result[79] = session.read_dependency(79)
        return result
    if number == 85:
        return {83: session.exchange(83), 347: session.read_dependency(347)}
    if number == 83:
        return {n: session.read_dependency(n) for n in (85, 347)}
    if number in MIXER_DEPENDENCY:
        n = MIXER_DEPENDENCY[number]
        return {n: session.read_dependency(n)}
    return {}


def _execute_candidate(engine, journal, session_factory, number, value, limits, *, clock=monotonic, supervised_previous=None, actor=None, customer=False, _owned_session=False):
    """Internal transaction core, NOT a public authorization boundary.

    Future live callers must separately authorize. The HA setter never calls
    this function. The engine lock spans reservation, session and final commit.
    """
    requested = validate_installation_candidate('SP', number, value, limits)
    if customer and (number not in LIVE_TRIAL_NUMBERS or actor is None):
        raise PermissionError('Only authenticated allowlisted customer settings supported')
    if number in EXTENDED_TRIAL:
        if not customer:
            raise PermissionError('Extended trial requires an authenticated customer caller')
        validate_trial_limits(number, limits)
    if supervised_previous is not None:
        previous = validate_installation_candidate('SP', number, supervised_previous, limits)
        if number != 69 or {previous, requested} != {20, 20.5} or limits != (20, 20.5):
            raise PermissionError('Supervised test restricted to the approved SP69 pair')
    with (nullcontext(True) if _owned_session else engine.exclusive_session()) as acquired:
        if not acquired:
            raise RuntimeError('Communication occupied')
        deadline = clock() + 15

        def operation():
            session = old = observed = None
            attempted = False
            try:
                if clock() >= deadline:
                    raise TimeoutError('Expired before session')
                session = session_factory(deadline)
                if type(session) is not BoundedNativeSession or session._deadline != deadline:
                    raise TypeError('Expected single-use bounded native session')
                session.login()
                if supervised_previous is not None or customer:
                    session.firmware()
                pre = session.exchange(number)
                old = pre.value
                if supervised_previous is not None and old != previous:
                    session.finish()
                    return Result(Outcome.REJECTED, old, requested, reason='Unexpected previous setting')
                if not pre.lower <= requested <= pre.upper:
                    session.finish()
                    return Result(Outcome.REJECTED, old, requested, reason='Outside controller limits')
                dependencies = {}
                if number in EXTENDED_TRIAL:
                    dependencies = _read_trial_dependencies(session, number)
                    try:
                        validate_trial_transition(number, old, requested, limits,
                                                  {n: r.value for n, r in dependencies.items()})
                    except ValueError:
                        session.finish()
                        return Result(Outcome.REJECTED, old, requested,
                                      reason='Trial dependency or installation check failed')
                if old == requested:
                    if customer:
                        session.firmware()
                    session.finish()
                    return Result(Outcome.UNCHANGED, old, requested, old)
                # Anything after this point can be uncertain, including logout.
                attempted = True
                ack = session.exchange(number, value=requested)
                back = session.exchange(number)
                observed = back.value
                if (pre.lower, pre.upper) != (ack.lower, ack.upper) or (pre.lower, pre.upper) != (back.lower, back.upper):
                    raise ValueError('Controller limits changed')
                if number in EXTENDED_TRIAL:
                    after = _read_trial_dependencies(session, number)
                    if dependencies != after:
                        raise ValueError('Trial dependencies changed during transaction')
                    validate_trial_transition(number, old, requested, limits,
                                              {n: r.value for n, r in after.items()})
                if supervised_previous is not None or customer:
                    session.firmware()
                session.finish()
                if (supervised_previous is not None or customer) and not clock() < deadline:
                    raise TimeoutError('Expired after supervised readback')
                if ack.value != requested or back.value != requested:
                    return Result(Outcome.MISMATCH, old, requested, observed)
                return Result(Outcome.CONFIRMED, old, requested, observed)
            except Exception as exc:
                return Result(Outcome.UNCERTAIN if attempted else Outcome.REJECTED,
                              old, requested, observed, reason=type(exc).__name__)
            finally:
                if type(session) is BoundedNativeSession:
                    session.close()

        return journal.execute_reserved(number, requested, operation, actor=actor) if actor is not None else journal.execute_reserved(number, requested, operation)


def _reconcile_candidate(engine, journal, session_factory, token, reviewed_value, actor, *, clock=monotonic):
    """Firmware-checked read-only session under the same lock; offline fixtures only."""
    validate_actor(actor)
    with engine.exclusive_session() as acquired:
        if not acquired:
            raise RuntimeError('Communication occupied')
        deadline = clock() + 15

        def readback(number):
            if clock() >= deadline:
                raise TimeoutError('Expired before reconciliation session')
            session = session_factory(deadline)
            if type(session) is not BoundedNativeSession:
                raise TypeError('Expected single-use bounded native session')
            try:
                if session._deadline != deadline:
                    raise ValueError('Mismatched session deadline')
                session.login()
                # Compatibility checks bracket the read; neither proves unique
                # controller identity nor protection from replayed responses.
                session.firmware()
                value = session.exchange(number).value  # never a setter
                session.firmware()
                session.finish()
                if not clock() < deadline:
                    raise TimeoutError('Expired after reconciliation readback')
                return value
            finally:
                session.close()

        return journal.reconcile(token, reviewed_value, actor, readback)


class RuntimeWorker:
    """One cancellation-safe executor operation, no queue or implicit retry."""
    def __init__(self, hass):
        self._hass = hass
        self.active = None
        self.closed = False
        self.last_result = None

    @staticmethod
    def _invoke(operation, expires):
        if monotonic() >= expires:
            raise TimeoutError('Expired before worker start')
        return operation()

    async def _publish(self, operation, expires, cleanup=None):
        try:
            result = await self._hass.async_add_executor_job(self._invoke, operation, expires)
            self.last_result = result
            return result
        finally:
            try:
                if cleanup is not None:
                    cleanup()
            finally:
                self.active = None

    @staticmethod
    def _consume(task):
        if not task.cancelled():
            task.exception()

    async def run(self, operation, *, start_timeout=5, cleanup=None):
        try:
            if self.closed or self.active is not None:
                raise RuntimeError('Runtime worker closed or busy')
            if type(start_timeout) not in (int, float) or not 0 < start_timeout <= 60:
                raise ValueError('Invalid worker start timeout')
            self.last_result = None
            task = asyncio.create_task(self._publish(operation, monotonic()+start_timeout, cleanup))
        except BaseException:
            if cleanup is not None:
                cleanup()
            raise
        self.active = task
        task.add_done_callback(self._consume)
        return await asyncio.shield(task)

    async def shutdown(self):
        self.closed = True
        if self.active is not None:
            try:
                await asyncio.shield(self.active)
            except Exception:
                # A failed operation is not a reason to prevent normal unload.
                # Its persistent pending record, if any, remains untouched.
                pass


async def require_admin(hass, context, confirmation):
    """Authenticate the actual HA service context, never a payload identity."""
    if confirmation is not True:
        raise PermissionError('Explicit administrator confirmation required')
    actor = validate_actor(getattr(context, 'user_id', None))
    user = await hass.auth.async_get_user(actor)
    if (user is None or getattr(user, 'id', None) != actor
            or getattr(user, 'is_active', False) is not True
            or getattr(user, 'is_admin', False) is not True):
        raise PermissionError('Active administrator required')
    return actor


class NativeWriteRuntime:
    """HA-facing disabled service and internal administrative primitives.

    Normal setup supplies no session factory. Provisioning and review have
    administrator-only HA actions; live reconciliation remains disconnected.
    """
    def __init__(self, hass, journal, *, _engine=None, _session_factory=None):
        self._hass, self._journal = hass, journal
        self._engine, self._session_factory = _engine, _session_factory
        self._worker = RuntimeWorker(hass)
        self._active = None
        self._closed = False
        self.diagnostics = unknown_snapshot('not_checked')
        self._customer_stats = dict(wait_timeouts=0, cancelled_before_submission=0,
            cancelled_after_submission=0, worker_busy_refused=0, validation_refused=0,
            last_outcome=None)
        self._pending_customer_done = None

    @classmethod
    def create(cls,hass,entry_id,host,port, *, engine=None):
        if not isinstance(entry_id,str) or not re.fullmatch(r'[A-Za-z0-9_-]{1,80}',entry_id):
            raise ValueError('Invalid entry identifier')
        path = hass.config.path('.storage',f'ha_heliotherm_native_write_{entry_id}.sqlite3')
        runtime = cls(hass,RuntimeJournal(path,endpoint_binding(entry_id,host,port)), _engine=engine)
        runtime._supervised_endpoint = (entry_id, host, port)
        return runtime

    async def async_request_change(self, number, value, *, context=None):
        # Initial customer entity trial: authenticated administrators only,
        # no specialist PIN, no unattended or contextless automation yet.
        if type(number) is not int or number not in NUMBERS or context is None or self._engine is None:
            authorize_write('SP',number,value)
        actor = await self._require_admin(context, True)
        endpoint = getattr(self, '_supervised_endpoint', None)
        if endpoint is None:
            raise PermissionError('No configured endpoint')

        def validate_current():
            entry = self._hass.config_entries.async_get_entry(endpoint[0])
            if entry is None or not self.matches_configuration(entry.entry_id, entry.data.get('host'), entry.data.get('port')):
                raise PermissionError('Configuration changed')
            limits = customer_limits(entry.data, number)
            if limits is None:
                raise PermissionError('Customer control is not enabled')
            requested = validate_installation_candidate('SP', number, value, limits)
            validate_trial_limits(number, limits)
            return requested, limits

        original = validate_current()
        if self._worker.closed or self._worker.active is not None:
            self._customer_stats['worker_busy_refused'] += 1
            raise RuntimeError('Runtime worker closed or busy')
        ticket = self._engine.begin_customer_wait()
        done = asyncio.Event()
        self._pending_customer_done = done
        acquired = transferred = False
        expires = monotonic() + 15
        try:
            while not acquired:
                if self._closed:
                    raise PermissionError('Runtime closed')
                remaining = expires - monotonic()
                if remaining <= 0:
                    raise TimeoutError('Customer communication wait expired')
                acquired = self._engine.try_customer_session(ticket)
                if not acquired:
                    await asyncio.sleep(min(0.05, remaining))
            # Recheck the actual caller and current entry while owning the slot.
            remaining = expires - monotonic()
            if remaining <= 0:
                raise TimeoutError('Customer communication wait expired')
            if await asyncio.wait_for(self._require_admin(context, True), remaining) != actor:
                raise PermissionError('Caller changed while waiting')
            if validate_current() != original:
                raise PermissionError('Customer configuration changed while waiting')
            requested, limits = original
            remaining = expires - monotonic()
            if remaining <= 0:
                raise TimeoutError('Customer communication wait expired')

            def operation():
                codec = NativeFrameCodec.from_installed()
                return _execute_candidate(self._engine,self._journal,
                    lambda deadline: open_bounded_session(endpoint[1],endpoint[2],codec,deadline),
                    number,requested,limits,actor=actor,customer=True,_owned_session=True)

            # The worker owns cleanup after submission, including caller cancellation
            # and expiry before executor start. Never release while I/O can continue.
            transferred = True
            result = await self._worker.run(operation, start_timeout=min(5, remaining),
                cleanup=lambda: self._engine.end_customer_wait(ticket, acquired=True))
            self._customer_stats['last_outcome'] = result.outcome.value if isinstance(result, Result) else None
            return result
        except TimeoutError:
            self._customer_stats['wait_timeouts'] += 1
            raise
        except asyncio.CancelledError:
            key = 'cancelled_after_submission' if transferred else 'cancelled_before_submission'
            self._customer_stats[key] += 1
            raise
        except (ValueError, PermissionError):
            self._customer_stats['validation_refused'] += 1
            raise
        finally:
            if not transferred:
                self._engine.end_customer_wait(ticket, acquired=acquired)
            done.set()
            if self._pending_customer_done is done:
                self._pending_customer_done = None

    def arbitration_diagnostics(self):
        """Volatile counters only; no controller I/O, no secrets."""
        engine = self._engine
        return {**self._customer_stats,
                'worker_active': self._worker.active is not None,
                'runtime_closed': self._closed,
                'arbitration': engine.arbitration_snapshot() if engine is not None else None}


    async def async_supervised_sp69(self, context, entry, direction, *, confirmation=False):
        """One administrator-confirmed test; no general-purpose setter."""
        actor = await self._require_admin(context, confirmation)
        if direction not in ('increase', 'restore') or self._engine is None:
            raise PermissionError('Supervised SP69 test unavailable')
        endpoint = getattr(self, '_supervised_endpoint', None)
        if endpoint is None or not self.matches_configuration(entry.entry_id, entry.data.get('host'), entry.data.get('port')):
            raise PermissionError('Configuration changed')
        preview, selected = staged_configuration(entry.data)
        if not preview or selected.get(69) != (20, 20.5):
            raise PermissionError('Explicit SP69 staging with exact test bounds required')
        previous, target = (20, 20.5) if direction == 'increase' else (20.5, 20)
        def operation():
            codec = NativeFrameCodec.from_installed()
            return _execute_candidate(self._engine, self._journal,
                lambda deadline: open_bounded_session(endpoint[1], endpoint[2], codec, deadline),
                69, target, (20,20.5), supervised_previous=previous, actor=actor)
        return await self._worker.run(operation)

    def matches_configuration(self, entry_id, host, port):
        """Reject a stale or closed runtime after endpoint or entry changes."""
        try:
            if type(port) not in (str, int):
                return False
            return not self._closed and self._journal.binding == endpoint_binding(entry_id, host, int(port))
        except (ValueError, TypeError):
            return False

    async def _require_admin(self, context, confirmation):
        if self._closed:
            raise PermissionError('Runtime closed')
        actor = await require_admin(self._hass, context, confirmation)
        if self._closed:
            raise PermissionError('Runtime closed')
        return actor

    async def async_provision_journal(self, context, *, confirmation=False):
        """Explicit first creation, no overwrite or controller communication."""
        actor = await self._require_admin(context, confirmation)
        await self._worker.run(partial(self._journal.provision_once, actor))
        # Do not return an earlier in-flight snapshot of the missing database.
        if self._active is not None:
            await asyncio.shield(self._active)
        return await self.async_diagnostics()

    async def async_review_reconciliation(self, context, *, confirmation=False):
        await self._require_admin(context, confirmation)
        return await self._worker.run(self._journal.reconciliation_record)

    async def async_reconcile(self, context, token, reviewed_value, *, confirmation=False):
        """Authenticated internal review; normal HA runtime has no transport."""
        actor = await self._require_admin(context, confirmation)
        if self._engine is None or self._session_factory is None:
            raise PermissionError('Physical reconciliation transport is not connected')
        return await self._worker.run(partial(_reconcile_candidate, self._engine,
                                             self._journal, self._session_factory,
                                             token, reviewed_value, actor))

    async def _refresh(self):
        try:
            try:
                self.diagnostics = await self._hass.async_add_executor_job(self._journal.snapshot)
            except Exception:
                self.diagnostics = unknown_snapshot('unavailable')
            return dict(self.diagnostics)
        finally:
            self._active = None

    async def async_diagnostics(self):
        if self._closed:
            return unknown_snapshot('closed')
        if self._active is None or self._active.done():
            self._active = asyncio.create_task(self._refresh())
            self._active.add_done_callback(RuntimeWorker._consume)
        return await asyncio.shield(self._active)

    async def async_shutdown(self):
        self._closed = True
        # A waiting request must finish its cleanup before this runtime is unloaded.
        pending = self._pending_customer_done
        await self._worker.shutdown()
        if pending is not None:
            await pending.wait()
        if self._active is not None:
            await asyncio.shield(self._active)
