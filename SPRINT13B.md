# Sprint 13B · Zeitprogramme

Install the single built module dist/menu/menu-card.js in place of the earlier menu resource. Keep the existing heliotherm-menu card and poll_status entity. Use a new resource URL and refresh the browser. The Sprint 13 backend supplies the administrator-only native_schedule_snapshot action. No Core restart is required.

Open Zeitprogramme → Programme laden and choose a programme. English terminology follows the integration setting independently of Home Assistant. The panel requires a Home Assistant administrator and a polling status entity linked to a config entry. The card waits up to 45 seconds for a fresh successful polling update before sending a single read. It never writes to the controller. A busy read may need another click.

Snapshots stay in the current card. Switching between previously loaded programmes reuses their displayed timestamps. Use Woche neu lesen to request a new snapshot. Liste erneuern clears the cached weeks on success. A failed refresh leaves the previous timestamp visible.

The controller reports Monday as day 0 and Sunday as day 6 on the validated installation. States 0 and 1 map to off/on for domestic hot water and circulation, and normal/setback for heating and mixer circuits. Other states are shown numerically. A programme in the list does not prove that the circuit is installed. Overlaps suppress the timeline for that day. Identical rows show their count. Alle Einträge shows each original slot, including equal start and end times.

Build and test locally with Python and Node.js.

```sh
python tools/build_menu_preview.py
node tools/test-menu-card.cjs
node tools/test-weekly-view.cjs
```
