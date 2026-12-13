# Native Heliotherm TCP

Reference hardware: Brötje BSW NEO 12, DI 3.1.5, Waveshare RS232/485/422 TO POE ETH in transparent TCP server mode. Use controller-specific serial settings and the correct RS232 wiring per equipment documentation; do not assume RS485 or Modbus conversion. Avoid opening energised enclosures. Keep the gateway isolated from untrusted networks.

Only one polling client may use the serial connection. Disable competing Brainhack, HA, Hercules and standalone clients before direct hardware tests. Registry utilities and offline tests do not access the serial link.

| Option | Default | Accepted range |
| --- | --- | --- |
| TCP port | 502 | Valid TCP port |
| Poll interval | 60 s | 30–600 s |
| Inter-request delay | 50 ms | 0–500 ms |
| Communication timeout | 5 s | 2–15 s |

Change options through the integration configuration UI. Options changes reload the entry. Zero delay still uses sequential requests; it is a hardware-specific experimental tuning option, not the recommended default. Increase the interval or delay if communication becomes unreliable. Enable optional sensors individually or using the registry utility. See [benchmarks](BENCHMARKS.md) and [testing](TESTING.md).
