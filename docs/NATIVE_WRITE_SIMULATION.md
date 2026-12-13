# Step 6D.1 — offline transaction model

Requires Step 6C.2. The simulator lives in tools, is not shipped in the integration ZIP, and accepts only its in-memory FakeController. No real transport, HA services, controller access or runtime approvals. The production policy still denies all writes.

Sequence: validate address/value, explicit simulation approval and installation bounds; pre-read and validate current value; skip unchanged; at most one simulated write; read back and compare exact Decimal values. Outcomes: rejected (before attempt), unchanged, confirmed, mismatch (valid but different readback), uncertain (exception after attempt). Mismatch and uncertain latch a global simulation modification block. Explicit read-only reconciliation of the affected address must succeed before clearing it. No retry or rollback. The caller must assess the reconciled value before any subsequent modification.

Tests cover default deny, unknown and invalid inputs, missing bounds, pre-read failure, invalid current value, unchanged, confirmed, send failures before/after application, invalid or failed readback, mismatch, reconciliation and rejection of other controller types.

Limitations: synchronous, single-caller simulation, in-memory latch only. No polling lock, cancellation, persistence, audit, freshness guarantees, real protocol encoding or hardware authorization. Simulated readback is not evidence of actual controller behavior. SP83 dependency remains a separate offline precheck, not a transaction candidate. Real transport integration requires independent review and explicit approval. Manifest unchanged; do not deploy dev.4.
