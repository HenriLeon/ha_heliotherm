# Step 6E.2 — Offline worker lifecycle prototype

The worker is a tools-only prototype using the Step 6E.1 engine lock and the
Step 6D.3 fixture transport. No HA service or physical transport is registered.
It is intended for use on one asyncio event loop. Each request owns the lock
inside its executor worker, not inside the awaiting caller. Cancellation of the
caller leaves the accepted request running; it is not an abort or rollback.
Concurrent submissions are rejected, not queued by the worker. Shutdown stops
admission and waits for the current worker; if the shutdown waiter is cancelled,
a subsequent shutdown can rejoin it. The fixture result is retained in memory.

The start timeout is an admission deadline checked after executor scheduling
and lock acquisition. The existing protocol simulation has a separate 15-second
cooperative deadline. Neither is a physical I/O timeout or a guarantee of bounded
shutdown. Real transport deadlines, stale-frame handling, persistent audit and
reconciliation, and HA lifecycle integration are still required. No runtime
files are changed. Tests use synthetic responses and a bounded thread gate.

Run `python tools/run_offline_tests.py` and separately, with htheatpump 1.3.2
installed, `python tools/test_native_framing.py`.

Result publication is performed by a shielded completion task on the event loop
before it returns to any waiter. This also handles an executor future that is
already complete when submitted. The completion callback only consumes exceptions;
it does not publish state. The immediate-completion regression test exercises
this ordering without timing sleeps.
