# HaHeliotherm for Home Assistant

[Installation](docs/INSTALLATION.md) · [Parameter auf Deutsch](docs/PARAMETER_DE.md) · [Parameters in English](docs/PARAMETER_EN.md) · [Troubleshooting](docs/TROUBLESHOOTING.md)

Monitor a Heliotherm or compatible Brötje heat pump in Home Assistant. The native integration groups readings by controller menu, shows energy use and supports selected customer settings and weekly schedules.

> [!NOTE]
> **Alpha preview · 1.0.45-dev.1**
> This branch is available for review. The [live upgrade](docs/ALPHA_VALIDATION.md) passed on one installation. Hardware coverage is limited and HACS distribution remains under review.

## Which gateway do you have?

| Your connection | Select in Home Assistant | Setup guide |
| --- | --- | --- |
| Transparent RS232 gateway, such as a Waveshare TCP server | **Native Heliotherm TCP (RS232)** | [Serial and network settings](docs/NATIVE_TCP.md) |
| Heliotherm RCG with Modbus TCP enabled | **Modbus TCP (RCG)** | [RCG setup and checks](docs/RCG_MODBUS.md) |

Both can listen on port 502. Choose the protocol from the gateway configuration. Only one polling client should use a given serial connection.

1. [Back up Home Assistant and install the component](docs/INSTALLATION.md).
2. Add **HaHeliotherm** under **Settings → Devices & services**. Existing users should keep their current entry.
3. Follow the guide for your gateway and compare the first readings with the controller.

## Explore the native integration

| I want to… | Start here |
| --- | --- |
| Find a parameter by name or MP/SP code | [Deutsch](docs/PARAMETER_DE.md) · [English](docs/PARAMETER_EN.md) · [CSV](docs/PARAMETERS.csv) |
| Change the terminology independently of my HA profile | [Language settings](docs/PARAMETER_LANGUAGE.md) |
| Browse the controller menus in a dashboard | [Menu card](docs/MENU_CARD.md) |
| Understand electricity, heat and COP readings | [Energy monitoring](docs/ENERGY.md) |
| Review weekly programmes and administrator controls | [Schedules](SPRINT13D.md) · [Second mixer](SPRINT13E.md) · [Journal checks](docs/NATIVE_ADMIN_SERVICES.md) |
| Diagnose missing values or connection problems | [Troubleshooting](docs/TROUBLESHOOTING.md) · [Gateway recovery](docs/NATIVE_GATEWAY_RECOVERY.md) |

The menu card is read-only. Purple entries identify specialist settings. A parameter appearing in the catalogue does not grant permission to change it.

## Manufacturer documentation

[Brötje manuals](docs/MANUFACTURER_DOCUMENTATION.md#brötje) · [Heliotherm RCG support](docs/MANUFACTURER_DOCUMENTATION.md#heliotherm) · [Waveshare serial servers](docs/MANUFACTURER_DOCUMENTATION.md#waveshare)

The parameter guides use the German [BSW NEO 8–20 installation manual](https://polo.broetje.de/pdf/7709620%3D1%3Dpdf_%28bdr_a4_manual%29%3Dde-de_ih_bsw_neo.pdf) (7709620-05, 26 July 2022). Open the [controller menus on page 40](https://polo.broetje.de/pdf/7709620%3D1%3Dpdf_%28bdr_a4_manual%29%3Dde-de_ih_bsw_neo.pdf#page=40) or [weekly programmes on page 42](https://polo.broetje.de/pdf/7709620%3D1%3Dpdf_%28bdr_a4_manual%29%3Dde-de_ih_bsw_neo.pdf#page=42) directly on Brötje’s POLO site. Check the edition against your controller. MP and SP addresses come from the project catalogue.

## What has been tested?

The native upgrade on a **Brötje BSW NEO 12** with DI 3.1.5 and Core 2026.12.2 restored all **575 readings**. The RCG path has simulated regression coverage. See [compatibility](docs/COMPATIBILITY.md) and [validation results](docs/ALPHA_VALIDATION.md) for the limits of these results.

## Review this preview

For feedback on wording or layout, include the page link, section heading, language and what you expected to find. For technical issues, use the [alpha feedback template](.github/ISSUE_TEMPLATE/alpha-feedback.md). Remove addresses and identifiers from examples.

[Roadmap](docs/ROADMAP.md) · [Changes](CHANGELOG.md) · [Release checklist](docs/RELEASE_CHECKLIST.md) · [Contributing](CONTRIBUTING.md) · [All documentation](docs/)

HaHeliotherm builds on [Michael Buchberger’s original integration](https://github.com/mbuchber/ha_heliotherm). Thank you to Michael and the upstream contributors. Redistribution rights and third-party assets remain under review.
