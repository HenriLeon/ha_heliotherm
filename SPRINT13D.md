# Sprint 13D · Zeitprogramme

Native TCP, administrators only. Use the matching dashboard module built with
`python tools/build_menu_preview.py`. The integration language controls the labels.
The Modbus interface and normal polling are unchanged.

Open **Zeitprogramme · Wochenansicht → Programme laden**, select a programme
and use **Woche neu lesen** for a fresh snapshot. Under **Schaltzeit bearbeiten**,
choose a weekday and a proposed shift. Review both affected intervals.
**Abbrechen** discards the preview. Only **Änderung an Wärmepumpe bestätigen**
submits the change from the card. The offer expires three minutes after the read.
Read the week again before making another change.

| Programme | Allowed changes |
| --- | --- |
| ZP Zirk. Pu. | Existing single AN window, start or end ±15 min. Schaltuhr (SP51) must be Ja. |
| ZP Warmwasser | Move an AUS/EIN transition by 15 min. |
| ZP Heizung | Move a NORMAL/ABSENKEN transition by 15 min. |
| ZP Mischer 1 | Same as heating, requires MKR1 Aktiviert (SP199) = 2. |
| ZP Mischer 2 | Same as heating, requires MKR2 Aktiviert (SP222) = 2. |

For the four additional programmes, a single full-day interval with an unused
opposite-state second slot can be split at 00:15 or 23:45. This changes the
first or last quarter-hour to the opposite mode. To undo, refresh and select
the original full-day mode. For ordinary moves, shift back to the original time.
Only distinct adjacent modes can be shifted. Arbitrary slot editing is unavailable.
Days with gaps, overlaps, unsupported states or unrecognised padding remain
read-only. An inactive circuit can still appear in the controller list.

## Transaction and recovery

The response-only admin action `native_weekly_change` takes the entry ID, programme,
weekday (Monday = 0), offered move, one-time user-bound token and explicit confirmation.
The backend reconstructs the target from its own snapshot. It checks all 49 entries
before writing and after both acknowledgements, with a live mixer check when applicable.
Only one programme and one day are changed. All schedule edits share the exclusive
session and the same durable `.circulation.pending` guard.

Two controller writes are required. An interruption can leave a gap.
If the result is uncertain, stop, inspect **Zeitprogramme** at the controller and
compare a fresh week with the local pending record. Preserve that file for manual
reconciliation. There is no automatic retry or rollback. The most recent verified
record is retained separately for each programme, with suffix `.circulation.confirmed`
or `.circulation.programN.confirmed`. These files contain private data.

Offline validation uses synthetic schedules. Live previews do not establish that
a controller will accept a write. Verify new programme types at the physical display.
