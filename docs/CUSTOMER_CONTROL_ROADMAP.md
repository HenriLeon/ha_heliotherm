# Customer control coverage — DI 3.1.5 / Brötje BSW NEO

Scope agreed 15 December 2026: all genuine Kunde/Benutzerebene writable functions, both Fachmannebenen read-only for now. Specialist writes remain a separate medium-term project. Controller WR and US flags are not access-level evidence. Do not equate catalogue bounds with safe installation limits.

## Physically validated (eight)

SP69,71,72,76,80,81,82,83. Keep existing opt-in administrator trial gates, journal, fresh dependencies and readback. SP80–82 return-temperature curve, SP83 DHW normal target. All restored 15 Dec.

## Next customer candidates (17 addresses, no live authorization in this package)

| SP | Function | Required evidence before authorization |
|---|---|---|
| 200,202,203 | Mischer 1 room target, warm-up, setback | Customer menu mapping, exact physical step, active circuit dependency SP199 and actual firmware metadata |
| 223,225,226 | Mischer 2 equivalents | Same, SP222 active; catalogue US=0 on reference installation, do not enable inactive equipment |
| 13,221,244 | Main and mixing circuit operating modes | Verify each enum independently; prevent unintended off/cooling/holiday/party transitions, check applicable circuit |
| 49,50,51 | DHW circulation blocking time, overrun and timer | Confirm customer access and actual displayed time mapping; observed maxima 900/600 sec differ from manual menu presentation |
| 249,250,251 | Heating/mixing party minimum target | Confirm exact menu mapping and applicability; avoid activating party mode implicitly |
| 85 | DHW minimum target | Customer menu documented, frost-protection role; separate thermal/hygiene review |
| 78 | Heating minimum return target | **Not a customer write candidate**: manual marks FME; included here only to avoid misclassification |

The first 16 entries excluding SP78 plus previously listed SP85 comprise 16 proposed addresses (8+16=24); count only unique eligible addresses. SP78 is excluded. No new setter addresses are added in Sprint 9. Operating modes and mixer 1/2 enum values are not assumed interchangeable. No write to safety protections, credentials, reset, commissioning or activation parameters.

## Functions without verified address mapping

Heating, DHW, circulation and mixer weekly schedules; holiday departure/arrival/enable; party duration; date/time; customer circulation flow-switch setting. Verify representation and access level via manual and controlled read-only captures, and classify hand-operation and fault acknowledgement separately. Do not infer native write commands.

References: Brötje 7709621-06, printed pp. 17–23, 25–29; observed DI 3.1.5 parameter catalogue. Menu headings are not proof of access to each nested field.
