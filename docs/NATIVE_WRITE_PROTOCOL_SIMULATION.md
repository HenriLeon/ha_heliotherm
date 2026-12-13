# Native write protocol simulation (6D.3)

Offline-only fixture model; no serial/TCP transport, HA imports or runtime wiring.
Uses recorded read-response field formats for SP69, SP71 and SP72. All values
in tests are fixtures; no write acknowledgement has been captured on hardware.
The checksum is a deliberately synthetic sum modulo 256, **not** the native
checksum algorithm. Headers 01/02 and zero-length compatibility frames are
rejected, not implemented. Headers 04/08 are modeled as weak acknowledgements;
a strong fixture pre-read and independent strong fixture readback are mandatory.

The simulator validates identity, field uniqueness, numeric syntax, candidate
and installation bounds, controller limits and matching acknowledgements.
Short transmission and exceptions are injected faults, not actual byte counts.
A 15-second simulated deadline is checked before and after each exchange; it
cannot interrupt blocking real I/O. Mismatch or uncertainty latches a global
in-memory block. No retry or rollback, no reconciliation clearing in this model.
No claim of protection against stale real frames or exactly-once controller
execution. Real framing, bounded serial I/O, stream resynchronization, shared
locking, persistence and explicit reconciliation are future gates.

Run `python tools/run_offline_tests.py`. No installation on HA is required.
The real approved write whitelist remains empty.
