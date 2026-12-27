# Sprint 13E · ZP Mischer 2

This extends [Sprint 13D](SPRINT13D.md) for native TCP. The stored second
mixer programme can be edited independently of the installed circuit.
Open **Zeitprogramme → Wochenansicht → ZP Mischer 2 → Schaltzeit bearbeiten**.
Only valid days with supported transitions appear. After correcting overlaps
at the controller, use **Woche neu lesen**. Review the two intervals and choose
**Abbrechen** to discard the preview.

If MKR2 Aktiviert (SP222) does not report type 2, the dashboard warns
that saved times may apply on future activation. The editor accepts only
known configuration values 0, 1 or 2. A missing reading blocks editing.
The backend binds the preview to the observed value, checks it again
before writing and after readback and never changes the circuit setting.
Equipment controls and ZP Mischer 1 eligibility are unchanged.

The controller may reject writes to an unused programme. Live acceptance
requires separate validation. The shared pending record and recovery
instructions in Sprint 13D apply to all five programmes.
