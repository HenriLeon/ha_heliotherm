# Dev.4 Sprint 2 — runtime foundation (read-only HA candidate)

> Historical checkpoint: see [Sprint 2B.2 runtime completion](NATIVE_RUNTIME_COMPLETION.md) for the updated implementation and remaining acceptance gates.

Baseline: Sprint 1, commit `c9b82bd`. This package is a runtime foundation,
not authorisation for physical native writes. The existing native polling and
Modbus paths are retained. The approved native write whitelist is empty.
The real write-session connection/login/logout factory is intentionally absent.

## Runtime components

- `native_write_transport.py`: strict normal-header frame parsing using the
  pinned `htheatpump==1.3.2` request/checksum helpers through an explicit
  `from_installed()` factory. No synthetic fallback in that factory. Recorded
  DI 3.1.5 SP 69/71/72 identities and metadata are checked, together with
  finite exact-decimal values and controller limits. Other firmware may differ.
- `BoundedNativeExchange` accepts an already-open socket-like stream. It reduces
  each send/receive timeout to a shared monotonic deadline, permits only one
  send invocation per exchange, assembles fragmented replies, refuses zero
  length and all non-normal headers, and closes/quarantines on failure. Short
  sends are not retried. The same 15-second deadline covers pre-read, write,
  acknowledgement and independent readback in the test transaction core.
  This is deliberately stricter than the offline simulation: even a weak
  acknowledgement is rejected. This may block otherwise valid controllers;
  do not relax the rule until physical response behaviour is understood.
- `native_write_journal.py`: explicit-provisioning-only, per-entry SQLite
  journal. Binds schema to a hash of HA entry ID and endpoint. This is logical
  configuration identity, not proof of physical controller identity. A committed
  pending reservation precedes any stream factory invocation. Transaction and
  audit completion are atomic. Missing/corrupt/mismatched storage, unresolved
  state or missing audit protections block operation. No automatic migration,
  reconciliation or reset is provided. Ordinary append-only triggers and
  state/latest-audit checks are not protection against privileged tampering or
  rollback of a complete database backup. Durability depends on storage.
- `native_write_runtime.py`: disabled HA-facing request boundary and asynchronous
  read-only journal snapshot, executed off the HA event loop and shielded from
  caller cancellation. Normal hub shutdown waits for an active snapshot. The
  private `_execute_candidate` transaction core is used only by offline tests:
  it validates installation bounds, holds the polling-engine lock through
  reservation, pre-read, one write, independent readback, session close and
  journal completion. It is not an authorisation boundary and is not called
  by any HA runtime path. An actual write-session factory is not supplied.

## HA integration

Native hub setup attaches the disabled service for its config entry. It does
not open or create any database. Polling does not read the journal. If the
optional Sprint 1 control preview is configured, its existing authorisation
status sensor refreshes a read-only journal snapshot using HA's normal sensor
update mechanism. A missing journal is expected: health `missing`, counters
and reconciliation unknown, approved parameters empty, transport disconnected,
write authorisation disabled. No journal provisioning is exposed to users.
Do not manually initialise or clear a journal. The number previews remain
registry-disabled by default and unavailable even if enabled. Setter calls
are denied before any I/O. Nothing changes for Modbus entries.

## Tests

`tools/run_offline_tests.py` runs the existing regression suite plus 35 tests in
`tools/test_native_runtime.py`. Synthetic checksum fixtures are explicitly
labelled. Two tests use only a local socketpair, not a network controller, to
verify actual socket timeout and framing behaviour. HA lifecycle tests use
explicit stubs. The new library-dependent tests in
`tools/test_native_runtime_framing.py` must be run separately with actual
`htheatpump==1.3.2`, along with the previous `test_native_framing.py`.
The exact installed library is not available in the Linux build environment;
those new tests were syntax checked but not executed there.

## Remaining Sprint 2 gates

Before connecting the runtime core to any live write session: inspect the
installed library login/logout and framing source; implement bounded connect,
login, logout and session ownership; establish physical controller identity,
gateway stale-response recovery and endpoint uniqueness; implement explicit
provisioning and authenticated, read-only reconciliation; integrate the actual
transaction worker and authorisation boundary; test those together using the
real library and offline fixtures. The existing deadline does not bound an
arbitrary session factory, SQLite commit latency or an arbitrary noncompliant
stream. No physical write is authorised by this package. The actual HA
runtime, registry, polling performance and options UI must be tested separately.
Do not deploy to operational HA as part of this Windows acceptance cycle.
