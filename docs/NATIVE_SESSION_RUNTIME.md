# Bounded native session foundation (Sprint 2B.1)

> Historical checkpoint: see [Sprint 2B.2 runtime completion](NATIVE_RUNTIME_COMPLETION.md) for the updated implementation and remaining acceptance gates.

The installed htheatpump 1.3.2 source identifies LIN and LOUT commands and an
OK-prefix response pattern. This adapter deliberately accepts only a complete
normal-checksum frame whose body is exactly OK. Real acknowledgement bodies
and headers have not been captured; incompatible responses fail closed.

BoundedNativeSession wraps an already-open BoundedNativeExchange. One absolute
monotonic deadline covers login, parameter exchanges and explicit finish.
It is single-use: no access before login or after close; no implicit retry,
reconnect, or logout on abort. Failed exchanges quarantine the stream.
The caller must hold the shared polling engine lock and own the underlying
exchange exclusively. Do not retain a second usable reference to its stream.

This wrapper is not yet connected to the runtime transaction core or HA.
The live write factory remains absent and the whitelist remains empty.
Connection establishment, physical session acknowledgements, stale gateway
buffers, journal provisioning, authorised reconciliation and HA worker wiring
remain unverified or unimplemented. Logout failure is raised to the caller;
future transaction integration must preserve persistent blocking if a write
may have occurred. No automatic rollback or retries are permitted.

Run `python tools/run_offline_tests.py` for the standard suite (235 tests).
Run both existing library-dependent framing suites separately (14 tests).
The 12 new session tests use synthetic checksums and in-memory streams only.
