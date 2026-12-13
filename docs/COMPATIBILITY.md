# Compatibility and evidence

| Item | Status |
| --- | --- |
| Brötje BSW NEO 12 / DI 3.1.5 | Native read-only hardware tested on earlier dev.3 |
| Waveshare transparent RS232 TCP gateway | Hardware tested |
| HA Core 2026.12.2 / HA OS 18.4 | Earlier live build tested |
| Python 3.13 Windows and Linux add-on | Combined candidate offline tests passed |
| Other Heliotherm models, firmware, air-source/defrost configurations | Unverified |
| Original Modbus TCP | Simulated regression only; physical hardware and real decoder/UI migration unverified |
| Older HA and HACS versions | Unverified; inherited minimum version metadata is not evidence |

576 addresses were discovered on one controller; this is not a universal register map. At the combined candidate baseline 326 addresses are exposed, with 575 public documentation rows and 186 translation gaps recorded. Some exposed values are equipment-dependent, some units and enum mappings provisional. No guarantee that all addresses are applicable or that all controllers use the same scaling. See the generated reference and [Modbus regression](MODBUS_REGRESSION.md).
