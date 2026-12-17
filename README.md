# HaHeliotherm — native TCP development preview

## Native TCP development · Sprint 10

**17 December 2026** — Sprint 9 completed operational acceptance. Sprint 10 focuses on verifying remaining customer-level controls and improving long-term monitoring.

- **11 of 24** candidate controls have passed physical verification.
- **7** more have trial implementations awaiting physical checks.
- **6** remain blocked. Both specialist levels remain read-only.

For each eligible trial, the plan is to verify the result at the controller, restore the original value and compare the transaction journal with the observed outcome. Any uncertain result pauses further testing.

This progress update does not change the software on `main` or announce a release.

## Earlier dev.3 preview and documentation

Experimental fork of [mbuchber/ha_heliotherm](https://github.com/mbuchber/ha_heliotherm), retaining original Modbus support and adding native Heliotherm RS232 over transparent TCP. Original author and contributors retain their attribution. Development version: `1.0.44-dev.3`.

**Not a public release yet.** Redistribution permission, combined live validation, and release packaging checks remain open. No licence file was found in the supplied original or development source archive. Do not infer permission from public visibility of a repository. See [release checklist](docs/RELEASE_CHECKLIST.md).

| Protocol | Functionality | Evidence |
| --- | --- | --- |
| Native Heliotherm TCP | Read-only monitoring, optional calculated sensors | Earlier dev.3 tested on DI 3.1.5; latest changes offline tested |
| Modbus TCP | Original read/write controls | Source comparison and simulated regression tests; hardware validation pending |

Native TCP is not Modbus TCP, even when both use port 502. Do not use competing clients on one serial connection.

## Documentation

- [Installation](docs/INSTALLATION.md), [native TCP configuration](docs/NATIVE_TCP.md)
- [Architecture](docs/ARCHITECTURE.md), [benchmarks](docs/BENCHMARKS.md), [troubleshooting](docs/TROUBLESHOOTING.md)
- [Compatibility](docs/COMPATIBILITY.md), [testing](docs/TESTING.md), [Modbus regression](docs/MODBUS_REGRESSION.md)
- [Parameter reference](docs/PARAMETERS.md), [CSV](docs/PARAMETERS.csv), [energy monitoring](docs/ENERGY.md)
- [Roadmap](docs/ROADMAP.md), [changelog](CHANGELOG.md), [contributing](CONTRIBUTING.md)

Native configuration sensors are read-only, including protection settings. Proposed future permissions in the catalogue do not grant writes. Keep gateways on trusted local networks; never expose raw TCP ports publicly. Do not reset counters or change protective settings merely to test monitoring.
