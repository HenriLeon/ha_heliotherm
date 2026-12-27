# HaHeliotherm — Sprint 10B development preview

HaHeliotherm builds on [Michael Buchberger’s original Home Assistant integration](https://github.com/mbuchber/ha_heliotherm). Thank you to Michael and the upstream contributors.

**Sprint 14** · Browse the native menu in [Deutsch](docs/PARAMETER_DE.md) or
[English](docs/PARAMETER_EN.md). Both guides cover 575 public addresses.
[Language settings](docs/PARAMETER_LANGUAGE.md) explain how to choose terms independently of the HA profile.
The [schedule editor](SPRINT13E.md) supports controlled administrator changes.

**17 December 2026** · [Sprint 10B diagnostics and control review](docs/SPRINT_10B.md) records the earlier diagnostics work.

## Earlier dev.3 baseline

Experimental fork of [mbuchber/ha_heliotherm](https://github.com/mbuchber/ha_heliotherm), retaining original Modbus support and adding native Heliotherm RS232 over transparent TCP. Original author and contributors retain their attribution. Development version: `1.0.45-dev.1`.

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
