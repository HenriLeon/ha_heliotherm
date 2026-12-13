# Step 6G.1 — consolidated offline native service

This prototype composes the existing worker lifecycle, shared engine lock,
protocol validator, bounded memory transport, persistent journal and audit,
and read-only diagnostic snapshot. It is not imported by Home Assistant.
The real native write whitelist is unchanged and empty.

`OfflineNativeService` accepts only an unused bounded fixture wire and an
explicitly provisioned offline journal. It takes the engine lock before
reservation, holds it through journaled execution and committed completion,
and publishes the result via the cancellation-safe worker. Failed completion
leaves a durable pending reservation. A fresh service cannot bypass an unresolved
journal. The fixture is single-use; a fresh fixture is needed for another
transaction. Reconciliation requires a separate unused bounded fixture, the
same engine lock, explicit acknowledgement and reviewed value. It is synchronous
and is not an HA event-loop API. Audit protection triggers must exist before
any reservation or reconciliation. Diagnostics never grant authorisation.

The fixture bridge transmits ASCII commands only to MemoryStream and uses
synthetic response checksums. The remaining deadline is forwarded to the
bounded transport and the protocol parser validates the returned frame again.
Transport failures quarantine the fixture. The engine is per instance, not a
cross-process lock. The SQLite prototype still holds a database write lock during
simulated communication. Storage failures propagate; callers must not equate
an exception with a known unmodified controller. No physical I/O, native framing
adapter, authenticated reconciliation, device identity binding, HA runtime
wiring, or physical gateway buffer recovery is implemented here. No claim is
made about real deadlines, power-loss durability, or stale data across physical
reconnections. Tests use synthetic frames and temporary journals only.

Run `python tools/run_offline_tests.py` (168 tests plus reference verification)
and separately `python tools/test_native_framing.py` (9 tests, requires installed
htheatpump 1.3.2). Do not deploy this prototype to production HA.
