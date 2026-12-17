# Sprint 10B · Native TCP continuity diagnostics

HaHeliotherm builds on [Michael Buchberger’s original Home Assistant integration](https://github.com/mbuchber/ha_heliotherm). Thank you to Michael and the upstream contributors.

This development build adds seven diagnostic entities without changing the polling schedule, wire protocol, access checks or write policy. All seven are computed locally. Home Assistant's administrative operational review includes the same fields under `polling`.

| Sensor | How to interpret it |
| --- | --- |
| Polling runtime started | UTC start of this hub instance. A new value marks a new counter window. |
| Last complete poll | Time of the last fully successful poll. A partial response can advance Last successful communication without advancing this timestamp. |
| Maximum complete poll gap | Longest elapsed time in seconds between two full responses, measured with a monotonic clock. Unknown until the second success. An ongoing outage appears here only after recovery. |
| Consecutive incomplete polls | Partial or failed attempts since the last complete poll. |
| Maximum consecutive incomplete polls | Longest such sequence in this runtime. |
| Polling overlap skips | Refreshes skipped while another refresh was active. |
| Polling engine skips | Attempts the polling engine returned as skipped. |

Skips do not change the incomplete streak. Both skip counters should add up to Skipped polling cycles. Check the age of Last complete poll for an ongoing outage. Reloading the integration or restarting Home Assistant resets these measurements. Compare snapshots only within the same runtime.

## Customer controls awaiting physical verification

Eleven of 24 customer candidates have passed physical checks. The following seven have trial paths. No physical tests are part of this diagnostics change.

| SP | Function | Required review before a supervised trial |
| --- | --- | --- |
| 13 | Operating mode | Verify controller-specific mode meanings. The trial policy restricts transitions to codes 1 and 4. |
| 50 | Hot-water circulation pump run-on | Confirm seconds and the interaction with the circulation schedule. |
| 51 | Hot-water circulation timer | Verify timer state and the installed pump before testing. |
| 223 | Mixer 2 room target | Verify circuit 2 is installed and SP222 reports type 2. |
| 225 | Mixer 2 warm-up offset | Same circuit check, then verify the controller's offset display. |
| 226 | Mixer 2 setback offset | Same circuit check, including the negative sign. |
| 249 | Heating circuit party-mode minimum return temperature | Check applicability and the active operating mode. |

SP49, SP85, SP221, SP244, SP250 and SP251 stay blocked. Both specialist levels stay read-only. Verify each eligible change at the controller, restore the original value and reconcile the journal before proceeding.

## Offline verification

Run `python tools/run_offline_tests.py` and `python tools/test_poll_continuity.py`. The latter covers partial responses, recovery, elapsed time, both skip paths and adapter exceptions. Run the separate framing and extended trial suites with the integration dependencies installed. No hardware is needed.

Windows and Ubuntu produced identical local candidate ZIPs. This is a development checkpoint. Public release terms and a joint alpha remain open.
