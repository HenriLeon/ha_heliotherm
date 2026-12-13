# Step 6B/6C — First offline validation rules

Scope: Brötje BSW NEO 12, observed DI 3.1.5. Candidate rules only, not a runtime whitelist.

| Address | Menu path | Documented bounds | Physical increment |
|---|---|---|---|
| SP69 | Heizkreis / Sollwert / Raum Soll | 10–25 °C | 0.1 °C |
| SP71 | Heizkreis / Sollwert / Aufheiztemp | 1–10 K | 1 K |
| SP72 | Heizkreis / Sollwert / Absenktemp | −10 to −1 K | 1 K |

Evidence: Brötje 7709621-06 (26 July 2022), p.22, fig.7; 7709620-05, pp.60–61, section 9.2.1; physical customer-menu verification reported by tester on 13 December 2026; existing native catalogue metadata. The offsets concern return-temperature setpoint adjustments. Bounds are documented adjustment ranges, not independently established safe operating ranges. No remote writes verified.

`validate_candidate` checks exact address, finite numeric type, bounds and increment using decimal arithmetic. It does not grant authorization. `authorize_write` unconditionally denies all requests; no code calls it from the integration yet. No transport, service, entity or manifest changes. Before runtime approval, establish controller identity, installation-specific bounds, opt-in and transaction locking, then perform explicitly approved hardware testing. Existing Modbus path unchanged.

Run `python tools/run_offline_tests.py`. No heat pump connection required. The manifest version stays unchanged until a later development checkpoint.
