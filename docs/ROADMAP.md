# Roadmap

[Overview](../README.md) · [Live validation](ALPHA_VALIDATION.md) · [Release checklist](RELEASE_CHECKLIST.md)

## Available for review

- Separate [native RS232](NATIVE_TCP.md) and [RCG Modbus](RCG_MODBUS.md) installation paths.
- [German](PARAMETER_DE.md) and [English](PARAMETER_EN.md) menu guides for 575 public addresses. Of these, 378 have a manual topic and 197 remain provisional.
- Supervised customer controls and weekly schedule editing on supported equipment. Specialist settings remain read-only.
- [Energy monitoring](ENERGY.md), background polling and [gateway recovery simulations](NATIVE_GATEWAY_RECOVERY.md).
- Verified upgrade from Sprint 14B on one live native installation.

## Before a prerelease

1. Complete sustained polling and physical gateway recovery checks in a maintenance window.
2. Review terminology, provisional menu placements and both languages on existing dashboards.
3. Validate clean installation and rollback in an isolated HA environment. Review CI, HACS, hassfest and dependency compatibility.
4. Seek physical RCG feedback and keep simulation results labelled separately.
5. Confirm upstream attribution, distribution rights, asset permissions and final release metadata.

## Later work

Keep legacy history migration separate from the live integration upgrade. Preserve original readings and check time ranges for overlaps before importing historical data. Diagnostic exports and optimisation guidance remain future work.
