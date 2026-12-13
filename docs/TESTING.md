# Testing

Run from the repository root with Python 3.13 in a separate development environment. The following are offline tests using stubs/simulated data; they do not communicate with the heat pump or require a running HA instance.

```sh
python tools/run_offline_tests.py
```

This invokes the six suites (12 polling, 14 hub, 4 efficiency, 4 reference, 6 Modbus, 4 packaging) and verifies generated documentation. Expected simulated failure messages are not failures when the suite reports OK. Actual HA runtime, library decoding, configuration UI and hardware tests are separate.

## Registry activation

Install `websocket-client` in the isolated development environment. From the HA add-on terminal the default WebSocket endpoint is `ws://homeassistant:8123/api/websocket`. For a remote endpoint use trusted `wss://` with valid TLS. An administrator access token is prompted without echo; keep it private and revoke when no longer needed.

```sh
python tools/manage_ha_entities.py --list-groups
python tools/manage_ha_entities.py --list-devices
python tools/manage_ha_entities.py --status
python tools/manage_ha_entities.py --group E
python tools/manage_ha_entities.py --group E --apply
```

Select a device with `--device DEVICE_ID` if ambiguous. Preview before applying, confirm with YES. Deliberately user-disabled entities require explicit `--include-user-disabled`. An interrupted batch can leave some entities enabled; rerun preview. Registry changes are not heat pump writes. Validate polling after activation.

## Live acceptance

Record commit, firmware, gateway, HA version, enabled entities and requested/valid counts. Test enable/disable, interval/delay, Ethernet/RS232 failure and recovery, reload and restart. For the reference workload, compare 173/173 at 30 s/0 ms with prior results. Verify unique IDs, optional descriptions/calculations, units, statistics and unavailable states. Do not deliberately change protective or energy counter settings. Run a fresh sustained test on the combined candidate after deployment; do not transfer the earlier build's stability result to the new build.

Standalone address and benchmark utilities require exclusive serial access; see [benchmarks](BENCHMARKS.md). Do not run these during an ongoing HA stability test.
