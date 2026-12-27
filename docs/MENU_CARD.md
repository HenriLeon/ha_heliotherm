# Sprint 11C · HaHeliotherm menu

Run `python tools/build_menu_preview.py` and `node tools/test-menu-card.cjs`. The output under dist/menu includes a standalone index.html, a bilingual menu.csv and a read-only menu-card.js module. Only the module goes in HA's www folder. Register /local/menu-card.js as a JavaScript module and add this card to an admin-only view, using the actual polling status sensor of the intended native entry.

```yaml
type: custom:heliotherm-menu
poll_status: sensor.example_polling_status
```

The card follows parameter_language from the selected polling sensor, independent of HA profile language. It joins sensor and binary sensor addresses within the same registry entry or device. An optional entities dictionary maps compact codes to explicitly chosen entity IDs. Missing values stay unlinked. The card neither polls nor writes. Existing manually named Lovelace views remain separate.

## Evidence

Brötje BSW NEO 8–20, 7709620-05, pp. 40–60, figures 22–45. Page numbers identify topics in the manual. Labels and menu branches are matched by meaning to the project's controller catalogue and normalized for navigation. They do not prove an address, access right or availability. Purple indicates specialist menu context. Confirm against the controller before use.

On the tested BSW NEO 12 with DI 3.1.5, changing Party M1 – VL_T min (SP250) locally and through HA confirmed the address in both directions. The controller's raw RLT label remains visible for comparison. The menu card remains read-only. This test does not establish a mapping for the second mixer or other firmware.

For older manually configured Zeitprogramme views, replace the provisional address warning with the following text only after local verification.

- DE · Nur Anzeige. Die Zuordnung von Party M1 – VL_T min (SP250) wurde an dieser Anlage bestätigt.
- EN · Read-only. Mixing circuit 1 party minimum flow temperature (SP250) was verified on this installation.

In tools/menu-routes.txt the fields are page, German path, English path and inclusive address ranges. M prefixes measurements, unprefixed numbers are SP. A dash in the page field puts a record in the separate technical tree pending menu evidence. Never infer write authorization from a route. Regenerate after catalogue changes. All 575 public codes must occur exactly once. No pairing data is included.

Michael Buchberger's upstream commit afbdbb7 changed only the manifest version to v1.0.45. This fork identifies the combined candidate as 1.0.45-dev.1.
