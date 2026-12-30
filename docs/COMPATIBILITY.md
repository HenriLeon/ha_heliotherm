# Compatibility and evidence

| Item | Status |
| --- | --- |
| Brötje BSW NEO 12 / DI 3.1.5 | Native monitoring verified after alpha upgrade. Selected customer controls and schedules tested on earlier builds. |
| Waveshare transparent RS232 TCP gateway | [V1.452 reference settings](NATIVE_TCP.md). Physical outage test pending on this candidate. |
| HA Core 2026.12.2 | Live upgrade passed. Clean install, live rollback and sustained validation remain open. |
| Python 3.13 | Current Windows offline suite passed. Earlier builds also tested on the Linux add-on. |
| Other Heliotherm models, firmware, air-source/defrost configurations | Unverified |
| Original Modbus TCP | Simulated regression only; physical hardware and real decoder/UI migration unverified |
| Older HA and HACS versions | Unverified; inherited minimum version metadata is not evidence |

The reference controller returned 180 foreground and 395 background addresses after the upgrade. Other controllers can differ in scaling, supported addresses and installed options. Some units, state labels and menu placements remain provisional. See the [parameter guide](PARAMETER_EN.md) and [Modbus regression](MODBUS_REGRESSION.md).
