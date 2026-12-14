# HaHeliotherm — project master plan

Checkpoint: 14 December 2026. This document consolidates recovered decisions from 13 December, the existing ROADMAP.md and explicitly agreed updates on 14 December. It is not a verbatim or exhaustive recovery of the earlier conversation.

## Original development agenda

- dev.3: native read-only monitoring, catalogue, parameter interpretation, performance, stability and existing Modbus regression.
- dev.4: explicitly enabled, individually validated customer-level writable parameters; default read-only. Complete the customer controls before expanding to specialist controls.
- dev.5: specialist controls with backend-enforced authorization, protected temporary unlock, timeout, rate limiting, audit and confirmation where appropriate. Preserve the manufacturer's access distinctions; do not assume SP/MP or WR flags establish access levels.
- Release only after combined live acceptance, stability, documentation, licence/attribution and packaging checks. The possible 1 January 2027 Brainhack monitoring cutover is conditional on reliability, not a public release deadline. Preserve Brainhack and its historical data.

## Customer-level scope

SP69 Raum Soll: 10–25 °C documented range; 0.5 °C physical adjustment increment confirmed 14 December (supersedes earlier 0.1 assumption). SP71 and SP72: customer-access offsets, 1 K increment. Heating curve submenu is customer-access; individually establish address mapping, increments, bounds and semantics before approving any controls. DHW customer setpoint SP83 remains pending dependency validation; SP347 WW Max is specialist-protected. Consult original Brötje manuals 7709621-06 and 7709620-05. Unknown, sensitive, reset and safety-critical settings remain excluded from remote writes.

## Architecture decision, 14 December

Dedicated transparent RS232/TCP gateway, one gateway physically connected to one controller. No mandatory heat pump serial number, SP3, WNA-ID or unique hardware fingerprint. SP3 diagnostic is optional and private; a zero value cannot identify a device and must not be changed for integration purposes. Bind opt-in to configured endpoint; require reauthorization on endpoint changes. SP9 is firmware compatibility only. Controlled network access and exclusive serial ownership are installation prerequisites. This is not device authentication or replay protection; wrong endpoint and physical reconnection risks remain. Retain strict framing, metadata checks, bounded sessions, installation limits, pre-read/readback, serialized polling, persistent journal and no automatic write retries. A HA PIN cannot protect direct raw gateway access.

## Current checkpoints

Operational Sprint 4: native-tcp-sprint4, 9991740a5e3880becbb490015b87e8148452904c; deployment accepted 14 December, writes disabled, journal clear. Development native-tcp-sprint5 at 973f717 before this document: physical read-only framing verified, SP69 manual A/B/A freshness experiment passed, half-degree correction and full Windows regression accepted, optional SP3 probe offline 12/12 passed; physical Liegenschaft displayed zero and probe correctly rejected before I/O. See NATIVE_PHYSICAL_CAPTURE.md. No physical native setter has been tested. Live reconciliation and writes remain disabled.

## Next implementation package (dev.4)

Review existing runtime and journal wiring against the agreed endpoint-based policy. Resolve remaining gateway fault/buffering safeguards and authorize only a narrowly bounded SP69 supervised test, with explicit confirmation, pre-read and independent readback, physical display check and separately authorized restoration. Do not enable other candidates by association. Once accepted, implement customer-level HA controls with backend checks; expand parameter by parameter. No new development-version roadmap is implied by internal sprint numbering.

Recovered earlier agenda is incomplete; further recovered decisions should be appended or reconciled explicitly, not silently invented.

## Supervised physical SP69 acceptance — 14 December 2026

Deployed code commit 4c75894c25f3b8f99da9c2045963aaac386a8481. Windows and Linux regression acceptance reported passed. Reproducible candidate SHA256 af4cdaf730b379631e87b116cbc1ef47213d106fc45746b630ee2a5c7805ea72. Deployment completed at 20:55:33 CET; rollback backup /config/heliotherm_dev/backups/sprint5-20261214-205319. Journal and marker preserved, SQLite integrity OK. Post-deployment sensor refresh and journal status verified. Initial unstaged service request correctly denied with zero reservations; exact staging 20.0–20.5 subsequently persisted.

Administrator-supervised SP69 increase 20.0 → 20.5 °C confirmed by protocol readback and independent physical display observation, journal confirmation at 20:04:27 UTC. Separately authorized restoration 20.5 → 20.0 °C confirmed by protocol and physical display, journal confirmation at 20:06:35 UTC. Final journal available, clear, no reconciliation required; reserved=2, confirmed=2; reconciled, unchanged, rejected, uncertain and mismatch all zero. Normal sensor refresh after the final write cycle explicitly confirmed by Henri. Supervised Sprint 5 acceptance closed; operational code remains at 4c75894. General writable HA entities remain disabled; fault-condition gateway buffering not fully validated. This is acceptance of the supervised physical cycle, not unrestricted writes or a public release.

Next: regular customer-level SP69 entity with explicit opt-in, validated bounds, backend checks and existing journal/locking/readback, then expand customer parameters individually according to original dev.4 agenda. No mandatory controller identity. Preserve dev.5 specialist protection roadmap.

## Revised scope decision — 14 December 2026, after Sprint 6

Henri explicitly requests combined multi-parameter sprint packages and grouped physical verification to reduce trips to the controller. Native customer controls are the priority. Both Fachmannebene levels remain read-only in HA for the current development phase, including the end-of-2026 target. Protected specialist writes and a secure unlock mechanism remain on the medium-term agenda; they are deferred, not cancelled. No specialist unlock, PIN or generic raw-write service is to be implemented in the current phase. Sensitive credentials remain excluded from public reads. Explicit backend allowlist for individually classified customer settings, default deny; WR=1 alone is not permission. Preserve physical controller access for specialist changes. Network isolation/access restrictions are necessary because a compromised HA host or another client with raw TCP gateway access could bypass integration policy. Customer bounds, dependency checks, locking, journal, readback and no automatic retry remain necessary. Gateway fault testing remains outstanding.

Sprint 6 deployed d29ca42223620fece575c16b10ac5cf12f9c0459; candidate SHA256 ce4871830ff2c501a16c368165d7ba70c7fdc999ab0d00cadd0b9070d9d06339; Windows/Linux accepted; deployment completed 21:17:58 CET. Regular SP69 HA number entity increase and restoration confirmed in journal, total reserved=4 confirmed=4, all other counters zero, journal clear and available. Physical increase verified at controller; final physical restoration display not independently confirmed yet. HA restoration and normal polling evidenced by screenshot. No general write release acceptance.

Next combined customer sprint: SP71/72, heating curve points and heating limit, DHW normal/min subject to dependency and safety validation, then other documented customer settings as evidence allows. Brötje 7709621-06 figure 7/8 and 7709620-05 section 9.2.5 support menu-level classification, not automatic approval of every parameter. Confirm exact protocol mapping, physical increment and installation limits before enabling; keep FME-labelled settings read-only. Batch offline acceptance and candidate deployment; group physical observation and restoration in one test session, no unattended multi-write script or blind retry. Operating mode, schedules, mixer and DHW controls require their own semantics/dependencies; not assumed approved.

## Medium-term specialist controls — clarification, 14 December 2026

Henri clarified that specialist writes are deferred, not removed from the roadmap. They are not required by year end or for the conditional Brainhack cutover. Current priority remains validated customer controls, read-only specialist diagnostics and operational reliability. Future specialist writes require a separately reviewed security design, backend-enforced access levels, explicit temporary authorization, automatic relocking, audit, parameter-specific manufacturer-approved limits and validation. Critical safety/protection settings and sensitive credentials remain excluded from remote writes unless separately reviewed; no generic raw setter. Network isolation remains necessary; integration authorization alone cannot protect a compromised host or raw gateway access. Diagnostic exports and optimization advice based on manufacturer documentation and observed data are useful medium-term goals. No specialist write implementation authorized by this clarification.
