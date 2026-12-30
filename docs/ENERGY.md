# Native TCP energy and efficiency monitoring (experimental)

All readings and calculations are read-only. Source units and counter behaviour
are based on DI 3.1.5 observations, not a universal firmware guarantee.

## Optional calculated sensors

Enable the desired sensors in the Home Assistant entity registry. They subscribe
to the required controller addresses automatically; the original numeric
entities need not be enabled. Existing subscriptions are deduplicated. A
calculation uses values from the same completed polling cycle (sequential reads,
not an atomic controller snapshot). Missing or invalid inputs produce an
unavailable state; no earlier values are substituted.

| Sensor | Formula | Unit |
| --- | --- | --- |
| Instantaneous heating COP | MP 89 (kW) × 1000 / MP 83 (W) | dimensionless |
| Cumulative heating COP | MP 52 / MP 53 | dimensionless |
| Cumulative DHW COP | MP 54 / MP 55 | dimensionless |
| Overall cumulative COP | MP 84 / MP 75 | dimensionless |
| Estimated average compressor cycle duration | SP 173 (h) × 60 / MP 41 | min |
| Estimated average DHW cycle duration | SP 171 (h) × 60 / SP 375 | min |

Instantaneous heating COP requires compressor on, positive thermal output and
positive electrical input. It is unavailable when idle or when thermal output
is nonpositive, including cooling where reported as negative. It is an estimate,
not a laboratory measurement; reported electrical input may exclude auxiliaries.
Cumulative ratios are valid only when both counters cover comparable periods.
They are not automatically annual, monthly or daily performance factors. The
cycle estimates use rounded controller operating hours and assume corresponding
start counts. Heating-only cycle duration is intentionally deferred because the
relationship between total and DHW starts is not yet verified.

## Energy Dashboard

MP 53, MP 55 and MP 75 have energy device class, kWh units and
`total_increasing` state class. These are provisional statistical candidates
based on observed accumulating electrical consumption. No controller counter
reset was performed in testing. Home Assistant handles detected resets according
to its own statistics rules; arbitrary counter adjustments or replacement can
produce incorrect statistics and must be reviewed. Do not reset the heat pump
counters merely to test this integration. MP 83 and MP 89 have measurement state
class and retain W and kW respectively. Thermal energy totals MP 52, MP 54 and
MP 84 intentionally have no state class pending verification of cooling,
offsets and reset behaviour.

After deployment, inspect Developer Tools > Statistics for errors and verify
changes against an independent meter before relying on these totals. For total
heat pump electrical consumption, use MP 75 as an individual device, or use MP
53 and MP 55 as separate components where appropriate. Do not count MP 75 and
its component totals together. If a separate electrical meter (e.g. Shelly)
already measures the same heat pump consumption, avoid counting both sources.
Thermal output is not electrical consumption. The integration does not configure
the Energy Dashboard automatically.

Negative MP 53, MP 55 and MP 75 readings are excluded from the polling snapshot.
The affected sensor and its dependent COP become unavailable. Diagnostics list
the failed address. A valid zero remains visible and the next valid reading
passes through without an offset. Signed thermal power is preserved.

If only one energy counter resets, a later ratio can look plausible while
covering different periods. Check the source histories before interpreting it.
The integration cannot distinguish a spurious zero from a real reset. It does
not rewrite statistics or join meter histories across controller replacements.

See [HA sensor state classes](https://developers.home-assistant.io/docs/core/entity/sensor/)
and [Recorder statistics](https://www.home-assistant.io/integrations/recorder/).

## Validation

Run `python tools/test_native_efficiency.py` and `python tools/test_native_hub.py`.
The tests cover unit conversion, state classes, missing samples, negative
consumption, zero resets and subsequent fresh readings. They exercise the
integration with HA stubs. Recorder itself is outside the simulator.

For a read-only installation check, compare the hourly changes from
`recorder.get_statistics` for MP 75 and MP 53 plus MP 55 over identical
completed hours. Compare differences at the precision of the counters.
Use the ratio of energy changes for a period COP only when both counters
cover that period without a reset. Averaging instantaneous COP samples
gives each sample equal weight regardless of consumption.
