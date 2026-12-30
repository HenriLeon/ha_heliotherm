# Native Heliotherm TCP

[Waveshare model and configuration resources](MANUFACTURER_DOCUMENTATION.md#waveshare)

Reference hardware: Brötje BSW NEO 12, DI 3.1.5, Waveshare RS232/485/422 TO POE ETH in transparent TCP server mode. Use controller-specific serial settings and the correct RS232 wiring per equipment documentation; do not assume RS485 or Modbus conversion. Avoid opening energised enclosures. Keep the gateway isolated from untrusted networks.

## Waveshare reference configuration

The owner supplied the settings below from the desktop utility and web interface.
They describe one working installation. For Home Assistant choose **Native Heliotherm TCP (RS232)**,
enter the local Waveshare address as the host and use **502** as the port.
The address placeholders below must be replaced with site values.

| Field | Observed value |
| --- | --- |
| Firmware | V1.452 |
| IP mode and device address | Static, `<waveshare-ip>` on a /24 network |
| Gateway and DNS | Both use `<router-ip>` |
| Work mode and device port | TCP Server, 502 |
| Transfer protocol | None (transparent serial) |
| Serial | 57600 baud, 8 data bits, no parity, 1 stop bit (8N1), no flow control |
| Framing rule | Maximum frame length 1300 bytes, maximum interval 3 ms |
| Keep alive | 60 s |
| No-data restart | Disabled. The displayed 300 s timer is inactive |
| Destination mode | Dynamic. The utility greys out the destination fields and the 12 s reconnect setting in server mode |
| Web interface | Port 80 for administration. The displayed destination port 4196 is also separate from the HA connection |
| Virtual serial, registration packet and periodic parameter sending | Off |
| RS485 multi-host and bus conflict detection | Off. The web interface shows protocol None and multi-host No |
| Advanced function selection | All boxes unchecked, including “No clear serial buffer when link” |

The utility lists Modbus TCP to RTU among the device capabilities. The active transfer
protocol is **None**. Leave conversion off for this installation. The buffer checkbox
records a setting only. Confirm actual behaviour after a dropped link during the
[hardware recovery test](NATIVE_GATEWAY_RECOVERY.md).

## Connect and verify

1. Follow the [installation and backup procedure](INSTALLATION.md). Save your existing gateway settings privately. Leave a working configuration intact. Confirm the serial profile for any other controller before using these values.
2. Select RS232 and transparent TCP server mode on the gateway. Use a stable LAN address and the configured listening port (502 on the reference installation). Keep protocol conversion off. Allow only one polling client on this serial connection. If Brainhack owns it, defer the handover until a planned cutover. Preserve MQTT history.
3. Add HaHeliotherm with **Native Heliotherm TCP (RS232)**, the gateway address and listening port. Choose German or English for the entry. Leave **Read all 575 parameters** off for the first check. Leave control trials disabled.
4. Check the polling status over several intervals. Compare a current temperature and operating mode with the controller. Check failures, skips and the last successful update. If data is unavailable, check the selected protocol, gateway ownership and serial profile before changing timing.
5. Enable the optional entities you need. For full coverage enable the catalogue option and check background progress separately. The [menu card](MENU_CARD.md) is a separate dashboard resource. Specialist entries remain read-only.

## Administrator checks

Monitoring requires no journal provisioning. Before any supervised control trial inspect
`ha_heliotherm.native_write_journal_status` with the exact config entry ID.
Use [journal actions](NATIVE_ADMIN_SERVICES.md) for first provisioning and review.
If reconciliation is required, stop changes, review the transaction privately and compare
the current controller value with the intended change. Review alone leaves it unresolved.
Never replay the command, clear the marker or provision over a lost database.
Keep writes disabled until the discrepancy has been resolved.

## Polling

| Option | Default | Accepted range |
| --- | --- | --- |
| TCP port | 502 | Valid TCP port |
| Poll interval | 60 s | 30–600 s |
| Inter-request delay | 50 ms | 0–500 ms |
| Communication timeout | 5 s | 2–15 s |

Change options through the integration configuration UI. Options changes reload the entry. Zero delay still uses sequential requests; it is a hardware-specific experimental tuning option, not the recommended default. Increase the interval or delay if communication becomes unreliable. Enable optional sensors individually or using the registry utility. See [benchmarks](BENCHMARKS.md) and [testing](TESTING.md).
