# Native write design — dev.4, steps 6A–6B

Baseline: b3146e3. This is a design and evidence register, not an enabled write API.
Native TCP remains read-only. The approved customer whitelist is empty.
Original Modbus controls are outside this policy and remain unchanged.

## Transaction requirements

- Default deny, explicit customer opt-in, exact SP address allowlist; never infer permission from WR, US or MIN/MAX.
- Verify controller model/firmware, parameter meaning, customer access, units, increment, installation-specific operating bounds and cross-parameter constraints before approving any address.
- Central backend validation, not just UI visibility. Reject unknown, restricted, specialist, non-finite, out-of-range and off-step values. No generic arbitrary-address write service.
- Serialize polling and writes using the same communication lock. Recheck authorization after acquiring it. Read fresh current value, skip unchanged values, send at most one write, read back and compare at verified controller precision.
- Distinguish rejected before send, unchanged, confirmed, mismatch and uncertain after send. Never blindly retry or automatically roll back an uncertain write. Reconcile with a fresh read before another modification.
- Cancellation/unload must wait for any active worker before releasing ownership. Clear stale values after uncertain communication; do not optimistically update entities.
- Record address, old/requested/confirmed value, outcome, timestamp and actor when available, without secrets. Do not expose credentials or unrestricted protocol data.
- The raw gateway is not protected by HA authorization. Keep it on a trusted network and ensure a single communicating client.

## Evidence register

All rows below are unapproved. Observed bounds are controller metadata, NOT recommended or validated write bounds. WR=1 for all these rows does not establish remote write permission. Access labels are provisional catalogue classifications.

| Address | Controller label | Observed MIN/MAX | Catalogue access | Disposition |
|---|---|---|---|---|
| SP13 | Betriebsart | 0 / 7 | customer | Investigate customer access |
| SP69 | HKR Soll_Raum | 10.0 / 25.0 | customer | Investigate customer access |
| SP71 | HKR Aufheiztemp. (K) | 1 / 10 | customer | Investigate customer access |
| SP72 | HKR Absenktemp. (K) | -10 / -1 | customer | Investigate customer access |
| SP76 | HKR Heizgrenze | 0 / 45 | technician | Defer to specialist review |
| SP80 | HKR RLT Soll_oHG (Heizkurve) | 15.0 / 40.0 | technician | Defer to specialist review |
| SP81 | HKR RLT Soll_0 (Heizkurve) | 20.0 / 50.0 | technician | Defer to specialist review |
| SP82 | HKR RLT Soll_uHG (Heizkurve) | 25.0 / 60.0 | technician | Defer to specialist review |
| SP83 | WW Normaltemp. | 10 / 75 | customer | Investigate customer access |
| SP84 | WW Hysterese Normaltemp. | 1 / 10 | technician | Defer to specialist review |
| SP85 | WW Minimaltemp. | 5 / 45 | customer | Investigate customer access |
| SP86 | WW Hysterese Minimaltemp. | 1 / 10 | technician | Defer to specialist review |

## First verification: SP69

Use the physical controller customer menu to confirm the exact label, displayed unit, current value and adjustment increment (without saving a change). Determine whether a technician PIN is required. Record model/firmware and menu path. Do not photograph or disclose PINs. Confirm how the setting interacts with heating curve/room feedback. No native write test until the read-only candidate has passed its operational acceptance, the protocol API has been reviewed and the user explicitly approves a controlled test. Do not infer the increment from TP/BIT. SP85 requires verification of its minimum-temperature semantics; do not treat it as an ordinary setback target without evidence.

## Acceptance gates

Offline policy tests precede protocol implementation; simulated transactions precede hardware writes. Approvals require documented evidence and a narrowly defined supported controller scope. No manifest version bump, runtime code or write policy change in this documentation step.
