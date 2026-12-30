# Manufacturer documentation

[HaHeliotherm overview](../README.md) · [Installation](INSTALLATION.md) · [Compatibility](COMPATIBILITY.md)

Choose the guide for the equipment you have. The external links below open manufacturer sites. The setup guides describe how to use that equipment with HaHeliotherm.

## Brötje

**BSW NEO 8–20** · [Installationshandbuch (German PDF)](https://polo.broetje.de/pdf/7709620%3D1%3Dpdf_%28bdr_a4_manual%29%3Dde-de_ih_bsw_neo.pdf) · 7709620-05 · 26 July 2022

| To check | Open in the manual | Compare in HaHeliotherm |
| --- | --- | --- |
| Controller menu structure | [Page 40 · Menu overview](https://polo.broetje.de/pdf/7709620%3D1%3Dpdf_%28bdr_a4_manual%29%3Dde-de_ih_bsw_neo.pdf#page=40) | [Deutsch](PARAMETER_DE.md) · [English](PARAMETER_EN.md) |
| Weekly programmes and party settings | [Page 42 · Zeitprogramme](https://polo.broetje.de/pdf/7709620%3D1%3Dpdf_%28bdr_a4_manual%29%3Dde-de_ih_bsw_neo.pdf#page=42) | [Schedule editor](../SPRINT13D.md) |

If your PDF viewer opens at the cover, enter the printed page number. The manual provides menu names and diagrams. MP and SP addresses come from the project catalogue.

For other models or editions, search [Brötje product documentation](https://www.broetje.de/service/produktdokumentation). Check the model and revision on your equipment before comparing menu entries.

## Heliotherm

**Remote Control Gateway (RCG)** · [Modbus TCP setup](RCG_MODBUS.md)

For a register list, ask your Heliotherm service partner for the **Modbus TCP register map** matching your controller and RCG firmware. Include both model names and firmware versions. Check the register addresses, scaling and access rights for your equipment before comparing values.

- [Heliotherm technical support and partner contacts](https://www.heliotherm.com/de/kontakt-heliotherm.html) · Start here for installation-specific documents.
- [RemoteControl sign-in](https://remotecontrol.heliotherm.com/) · Opens the manufacturer portal for existing users. For the Home Assistant host field, use the local gateway address.

## Waveshare

**Transparent RS232 serial server** · [Native TCP setup and observed V1.452 settings](NATIVE_TCP.md#waveshare-reference-configuration)

Check the full model name on the case, including any suffix. The following references cover the **RS232/485/422 TO POE ETH (B)** variant. The reference installation records firmware V1.452, but its hardware suffix has not been confirmed.

- [Product page](https://www.waveshare.com/rs232-485-422-to-poe-eth-b.htm) · Compare the model and connectors.
- [Waveshare wiki and configuration resources](https://www.waveshare.com/wiki/RS232/485/422_TO_POE_ETH_%28B%29) · Look for TCP Server mode and serial settings.

For the native connection, select transparent transfer. Port 502 alone does not identify the protocol.
