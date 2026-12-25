# Sprint 11 customer controls

Development candidate for native TCP on DI 3.1.5. Modbus behaviour is unchanged.
The catalogue describes protocol metadata. Only direct customer-menu evidence can
establish that a control is adjustable without specialist login.

| SP | Coverage | Conditions |
|---|---|---|
| 69, 71, 72, 76, 80–83, 200, 202, 203 | Previously checked on hardware | Retain existing opt-in and installation limits |
| 13, 50, 51, 223, 225, 226, 249 | Existing supervised trials | Verify mode pair, circulation hardware, mixer activity or party setting as applicable |
| 49 | New circulation blocking time trial | Verify seconds and a one-second menu increment |
| 85 | New minimum DHW trial | Verify a one-degree step and local DHW requirements. Read SP83 and SP347 before and after |
| 250, 251 | New mixer party minimum trials | Verify a one-degree step, party behaviour and active circuit type 2 via SP199 or SP222 |
| 221, 244 | Preview only | Need independent menu access evidence and mode mappings for each circuit |

All four additions default to disabled. In the native integration options,
enable preview and stage only a locally verified setting. Enter two adjacent
limits including the original value. Confirm the local mapping and explicitly
enable its trial. Existing preview entities cannot grant write access.
Use an administrator account with a healthy provisioned journal. Keep the
relevant mixer activation reading enabled. Inactive circuits are excluded.
The controller must match the verified metadata, including WR=1 and US=1.

## Physical checks

1. Back up the integration and journal. Record a successful operational review
   and a private configuration snapshot. Missing readings require investigation.
2. Record the original, one-step proposal, unit and dependencies per eligible
   setting. Separate incompatible mode, switch and temperature changes.
3. Check each original again immediately before requesting a change. Proceed
   serially only after confirmed readback and a clear journal. Stop for any
   discrepancy. Never resend a request with uncertain outcome.
4. Verify changed values at the controller on visit one. Restore in reverse
   order after checking that each trial value still matches. Preserve intervening
   edits. Account individually for any incomplete restorations.
5. Verify originals on visit two. Begin 20–24 hours of observation only after
   all restorations and journal checks pass. Record runtime changes, full-poll
   gaps, skips, failures and journal outcomes before specialist coverage.

Schedules, holidays, party duration, clock and flow-switch functions still lack
verified mappings. See [the customer roadmap](CUSTOMER_CONTROL_ROADMAP.md).
Offline tests cover simulated transactions. Physical verification remains pending
for the new controls.
