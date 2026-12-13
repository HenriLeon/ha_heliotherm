# Native session ownership — Step 6E.1

The existing per-engine non-blocking threading lock is now exposed through
`NativePollingEngine.exclusive_session()`. Polling uses the same context manager.
A competing caller receives False and must perform no I/O. Ownership is held
through the entire synchronous worker operation and released in a finally block.
The context is non-reentrant. There is no queue or fairness guarantee.

The offline tests hold this slot around the existing protocol simulator, verifying
that polling and another owner cannot enter during pre-read, write or readback.
An uncertain simulated transaction still blocks subsequent simulated writes, but
monitoring may resume after the session finishes. There is no runtime write entry
point, no new authorisation and no change to the approved whitelist.

The lock is per engine, not per physical controller across multiple HA entries,
processes or external applications. Continue to prohibit parallel pollers.
Cancellation, shutdown of future write workers, bounded physical transport,
stale responses and durable reconciliation are subsequent milestones. Do not
hold this synchronous context across async awaits or release it from another
worker. No real transport is exercised by these tests.

Run `python tools/run_offline_tests.py` (100 tests plus catalogue verification).
Separately run `python tools/test_native_framing.py` with htheatpump 1.3.2 installed
(9 existing tests). The runtime polling module changes, so the integration ZIP
checksum changes even though native TCP remains read-only. Do not deploy dev.4.
