# Step 6B/6C — First offline validation rules

Scope: Brötje BSW NEO 12, observed DI 3.1.5. Candidate rules only, not a runtime whitelist.

| Address | Menu path | Documented bounds | Physical increment |
|---|---|---|---|
| SP69 | Heizkreis / Sollwert / Raum Soll | 10–25 °C | 0.5 °C |
| SP71 | Heizkreis / Sollwert / Aufheiztemp | 1–10 K | 1 K |
| SP72 | Heizkreis / Sollwert / Absenktemp | −10 to −1 K | 1 K |

Evidence: Brötje 7709621-06 (26 July 2022), p.22, fig.7; 7709620-05, pp.60–61, section 9.2.1; physical customer-menu verification reported by tester on 13 December 2026, corrected for SP69 on 14 December 2026; existing native catalogue metadata. The offsets concern return-temperature setpoint adjustments. Bounds are documented adjustment ranges, not independently established safe operating ranges. No remote writes verified.

`validate_candidate` checks exact address, finite numeric type, bounds and increment using decimal arithmetic. It does not grant authorization. `authorize_write` unconditionally denies all requests; no code calls it from the integration yet. No transport, service, entity or manifest changes. Before runtime approval, establish controller identity, installation-specific bounds, opt-in and transaction locking, then perform explicitly approved hardware testing. Existing Modbus path unchanged.

Run `python tools/run_offline_tests.py`. No heat pump connection required. The manifest version stays unchanged until a later development checkpoint.

## Step 6C.2 — Installation limits and dependency precheck

`validate_installation_candidate` requires explicit bounds for one existing candidate. Both bounds must be on the verified adjustment grid and inside documented bounds. The requested value must satisfy both layers. Missing, reversed, non-finite or expanded bounds are rejected. No installation profile is approved or persisted; all numerical examples in tests are synthetic, not recommended settings.

The catalogue identifies SP83 as `WW Normaltemp.` (10–75 °C) and SP347 as `WW Normaltemp_Gw_max` (45–75 °C). Brötje 7709620-05 p.63 describes WW Norm as limited by WW Max. Tester reports SP83=50 °C and SP347=55 °C. `precheck_dhw_normal_bounds` models the intersection of explicitly supplied installation bounds and this dependency. Invalid/missing dependency values deny the check. It is an offline bounds-only experiment, not full validation: identity, physical access, increment, dependency freshness, installation safety, and the relationship to WW Min remain outstanding. Neither SP83 nor SP347 is added to CANDIDATES. Do not treat cached values as sufficient for a future transaction; re-read dependencies under the shared communication lock. No write permission, transport, configuration, or HA entity changes. All writes still denied.

## Sprint 5 correction — SP69

Brötje 7709621-06 pp.15, 22, 28 and 7709620-05 pp.37, 45, 60 confirm the range but do not specify the increment in those sections. The tester confirmed a 0.5 °C customer-menu increment on DI 3.1.5 on 14 December 2026. A one-decimal-place wire value does not establish a 0.1 °C adjustment increment. The offline candidate policy and preview now use 0.5 °C; smaller remote increments are unverified and prohibited. Existing staged limits off this grid must fail validation rather than be rounded. No runtime authorization is granted.
