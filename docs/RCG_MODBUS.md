# RCG installation over Modbus TCP

[Heliotherm support and register documentation](MANUFACTURER_DOCUMENTATION.md#heliotherm)

The original RCG path has [simulated regression coverage](MODBUS_REGRESSION.md).
Physical RCG installation, upgrade and recovery still require verification.

1. Follow the [backup and file installation steps](INSTALLATION.md). Record the RCG LAN address, Modbus TCP port and current entity IDs. Confirm Modbus TCP is available on the RCG. Leave working gateway settings unchanged.
2. For an existing installation keep the original entry. Entries without a protocol field default to Modbus. For a fresh installation add HaHeliotherm, enter a name, host and configured port, and choose **Modbus TCP (RCG)**. A transparent Waveshare RS232 connection uses the [native guide](NATIVE_TCP.md).
3. Check startup logs for PyModbus import or connection errors. Compare temperatures, operating mode and entity availability with the controller across several polls. Record Core and PyModbus versions. Native catalogue options and journal actions do not apply here.
4. Keep automations that send commands paused during acceptance. Confirm existing controls are present without sending test writes. Arrange any physical change and restoration separately with the owner.
5. Check entry reload and recovery after a planned gateway outage. Record stale values, duplicates and failed reads. If the upgrade fails, follow the [rollback procedure](INSTALLATION.md#rollback). Share only redacted observations.
