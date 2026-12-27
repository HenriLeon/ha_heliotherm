# Sprint 13 · Zeitprogramme

Local read-only pilot for Native TCP. The first step is to identify the programmes the controller actually advertises. No schedule entity, regular polling, dashboard editor or schedule write is enabled. Modbus is unchanged.

## First supervised comparison

After deployment and a healthy regular poll, an active HA administrator can open Developer tools → Actions and request the programme list.

```yaml
action: ha_heliotherm.native_schedule_snapshot
data:
  config_entry_id: "<loaded native entry ID>"
```

Add the integer field `program` under `data` using the index returned for the desired programme. Omit it for discovery. The action rereads the list before requesting the week. Verify the returned programme name before comparing. Keep these responses private because schedules may reveal household routines.

At the controller use the normal user menu **Zeitprogramme → ZP Zirk. Pu.** Compare a weekday and a weekend day with different switching times if possible. Record start, end and displayed state for each slot, including unused slots. **Schaltuhr (SP51)** enables the timer and does not contain its switching times. Leave it unchanged.

Other manual branches include **ZP Heizung**, **ZP Warmwasser**, **ZP Mischer 1** and **ZP Mischer 2**. A menu entry alone does not establish an active circuit. See Brötje 7709620-05, Fig. 24 and pp. 69–72.

## Limits

The action requests PRL and at most 49 PRE entries under the shared connection lock. It accepts up to 16 programme descriptions and reads only seven-day programmes with up to seven entries per day. The six-second budget is checked between requests. A pending socket operation and cleanup can extend elapsed time. Busy or unsupported requests fail without automatic retries. A failed read returns no partial week.

Day, slot and state are raw protocol numbers. Equal times and 24:00 are preserved. Verify weekday order, unused slots and state meanings before adding translated labels to the dashboard. Check the operational review for any poll skips or failures after each trial. Stop on discrepancies. A snapshot is sequential and does not guarantee that the controller was unchanged during the read.
