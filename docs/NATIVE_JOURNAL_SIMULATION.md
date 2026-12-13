# Step 6F.1 — persistent reconciliation prototype

Offline only. `JournaledSimulation` wraps the exact fixture protocol simulator,
not the HA hub or real transport. Use a separate SQLite file per simulated
controller. Explicitly initialize only during first-time provisioning. Opening
an existing journal never creates a replacement. A missing, unreadable or
invalid database prevents execution. Do not initialize a replacement to bypass
reconciliation.

A reservation is committed with SQLite synchronous=FULL before even the
pre-read. This deliberately errs on the conservative side: a crash before any
transmission can leave a pending record. A second database transaction holds
an exclusive writer reservation across the simulated exchange and completion;
the token and pending status are checked again before communication. A failure
before committing completion leaves the prior pending record intact. Confirmed,
unchanged and rejected results clear the block; mismatch and uncertain retain it.
Exceptions propagate, and no retry or rollback is issued to the controller.

Explicit fixture reconciliation requires the matching transaction token, an
unused fixture stream, a strong identity-checked response and an acknowledged
expected observed value matching the fresh read. Reconciliation sends only a
read request. The simulated controller's own in-memory block is not cleared;
use a new simulator after recovery. No automatic reconciliation on restart.

This is a singleton state journal, not a complete audit history. It is not yet
wired to OfflineWorker or the HA communication lock. Tests reopen the database
and inject persistence failures; no actual power-cut or storage crash test was
performed. SQLite durability depends on filesystem and storage guarantees.
The prototype does not defend against deletion followed by manual reprovisioning,
restoring an older database, deliberate database edits, or wrong device binding.
Production must establish device identity, storage lifecycle, exclusive physical
communication, actual fresh readback and authorized review. No hardware writes
are enabled. No runtime integration files are changed.

Run `python tools/test_native_journal.py` or the regular offline suite.
