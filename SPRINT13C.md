# Sprint 13C · ZP Zirk. Pu.

Controlled pilot for administrators on Native TCP. The first deployment is for preview and cancellation. Live schedule writes have only been exercised against simulated devices. Do not rely on a two-slot edit being atomic.

## Preview

In HaHeliotherm → MP · SP → Zeitprogramme · Wochenansicht select Programme laden → ZP Zirk. Pu. → Schaltzeit bearbeiten. Select a weekday and move Beginn or Ende by one 15-minute step. Check the original and proposed Zirkulation AN interval. **Abbrechen** discards the draft without sending a change. The other four programmes remain read-only.

The editor expects programme index 1 named Zirkulationspumpe, seven days, seven slots, two states and a 15-minute grid. Each day must have a continuous AUS / AN / AUS pattern covering midnight to midnight, followed by four zero-duration AUS slots at 24:00. No interval may disappear. A fresh snapshot is required after each attempt. Only the latest eligible snapshot per entry is valid, for three minutes and only for the administrator who read it.

## Confirmation and recovery

The final confirmation is only available briefly following a successful polling update. It initiates a real change immediately. The backend checks the native entry, user, journal, communication lock, firmware metadata, entire previous week and Schaltuhr (SP51) = Ja. A concurrent change can still occur at the physical controller. No specialist login or change to the timer switch is involved.

The controller accepts individual entries. The shorter interval is written first, then its neighbour. Each command is sent once. A failure between them can leave a gap. Acknowledgements and the full week are checked before reporting success. No automatic replay or rollback. Independently verify the result on the user display under Zeitprogramme → ZP Zirk. Pu. before continuing.

If an operation is interrupted, do not repeat it. Review all seven days at the controller and read the week again. Compare the original and proposed week in the private .circulation.pending file next to the integration journal in HA storage. A pending record blocks further schedule writes across restarts. If necessary restore the original at the physical controller. Preserve the record and obtain a maintenance review before clearing a hold. The .circulation.confirmed file stores the latest confirmed transaction. Both files include private data and belong in protected backups only. The existing parameter journal counts parameter writes separately.

## Offline verification

Run python tools/run_offline_tests.py, python tools/build_menu_preview.py, node tools/test-menu-card.cjs and node tools/test-weekly-view.cjs. Deploy the matching integration and versioned menu module together. Never include a household schedule in a public release.
