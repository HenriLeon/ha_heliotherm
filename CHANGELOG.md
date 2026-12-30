# Changelog

## 1.0.45-dev.1 — unreleased combined candidate

### Alpha acceptance

- Separate native setup preferences, German and English terminology, optional background polling and a bilingual menu covering 575 addresses.
- Added supervised customer changes and schedule editing. Specialist parameters remain read-only. The second mixer schedule has simulation coverage only.
- Invalidate stale background readings after a foreground outage and reject negative electrical energy readings. These conditions were tested in simulation.
- Native upgrade on Core 2026.12.2 restored all 575 readings and preserved the entity registry, journal and saved schedule confirmations.
- Added archive dependency checks and temporary-directory install, upgrade and rollback tests.

### Earlier development baseline

- 576 discovered addresses on DI 3.1.5; 575 public reference rows, excluding a sensitive pairing-code entry.
- Catalogue-driven optional sensors, subscription-based polling, diagnostics and configurable interval/delay/timeout.
- Legacy demand and mode codes retained; optional bilingual descriptions, integer counters, provisional runtime units and possible saturation indication.
- Advisory hardware applicability; no automatic removal of entities.
- Six optional COP/cycle estimates and provisional electrical energy statistics metadata.
- Registry activation utility and reproducible Markdown/CSV documentation.
- 40 offline regression tests passed on Windows and HA add-on Linux at commit `3bec409` (13 December 2026).
- Earlier live build: 173 addresses, automatic recovery from Ethernet and RS232 disconnection, reload and Core restart. three-hour test in progress; combined candidate not yet deployed.

## 1.0.44-dev.2

20 native parameters, individual parameter error handling; initial reconnect and restart tests.

## 1.0.44-dev.1

Initial native TCP integration and read-only communication.

## 1.0.43

Original Modbus baseline, commit `1d458a4`. See upstream history for original changes.
