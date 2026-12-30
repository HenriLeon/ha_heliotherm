# Native upgrade results

[Overview](../README.md) · [Compatibility](COMPATIBILITY.md) · [Release checklist](RELEASE_CHECKLIST.md)

**30 December 2026** · The upgrade from Sprint 14B passed on a Brötje BSW NEO 12 with DI 3.1.5, a [Waveshare V1.452 gateway](NATIVE_TCP.md) and Home Assistant Core 2026.12.2.

## What changed?

The integration clears stale background readings after a foreground outage and discards negative electrical consumption totals. Both conditions were tested in simulation. The live upgrade tested startup and normal polling. No controller settings changed during deployment.

## Before and after

| Check | Observation |
| --- | --- |
| Previous build | 7,068 successful polls and 1,413 complete background sweeps |
| Installation | Configuration checks passed before and after a single Core restart. Installed files matched the locally tested package. |
| Registry | All 786 entity IDs, device links and enabled states were preserved. 629 entities were enabled. |
| Controller data | The first poll returned 20 readings. After subscriptions loaded, all 180 foreground readings and 395 background readings were present. |
| Dashboard | The parameter overview showed 575 of 575 and the background count showed 395 of 395. |
| Administrator state | Journal, provisioning marker and four schedule confirmations matched the backup. No pending transaction. |
| Initial observation | 19 successful polls and three complete background sweeps. No partial, failed or skipped polls. |

## How to interpret the results

The foreground count depends on enabled entities. An initial count below the final total can be normal while subscriptions load. Check the latest successful poll and allow a full background sweep before investigating missing values.

The previous build’s uptime does not count towards the new build’s 20–24 hour observation. The rollback files were verified without reverting the live instance. A physical gateway interruption, clean installation, live rollback and physical RCG tests remain separate checks.

See [installation and recovery](INSTALLATION.md), [simulation results](NATIVE_GATEWAY_RECOVERY.md) and [Modbus regression coverage](MODBUS_REGRESSION.md).
