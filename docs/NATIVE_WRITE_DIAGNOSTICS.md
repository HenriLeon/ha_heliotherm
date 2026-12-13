# Step 6F.3 — Offline write diagnostics

The standalone `snapshot(Journal(...))` function reads state and audit counts in one SQLite read transaction using `mode=ro` and `query_only`. No controller or HA runtime is accessed. No database is provisioned. The authorization flag is always false, independently of journal health.

Counts are lifetime persisted completion events, not all user requests or physical write attempts. Reconciliation does not retroactively convert an uncertain outcome to confirmed. Reserved and reconciled events have separate counters. The last outcome describes the last completed transaction, not a pending reservation; `state` describes the current journal state. Last confirmed timestamp and address describe the most recent confirmed completion. No raw parameter values, transaction tokens, paths or failure messages are returned.

Unavailable storage, invalid state, missing schema/protection or unexpected completion outcomes produce unavailable diagnostics with unknown (`None`) counters and reconciliation status, never zero or false clearance. Health means the snapshot queries and basic structural checks succeeded; it is not a full integrity, tamper or durability check. Trigger checks verify names only. A concurrent writer may cause a busy snapshot or leave the previous committed state visible; diagnostics are informational, not an authorization or locking mechanism. Pending can mean active or interrupted. All native runtime writes remain disabled.

Run `tools/test_native_write_diagnostics.py` or the standard offline runner. HA diagnostic entities, asynchronous refresh, physical transport integration, device binding and production persistence remain future work.
