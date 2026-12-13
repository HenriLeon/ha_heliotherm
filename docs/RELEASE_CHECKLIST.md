# dev.3 release gates — 13 December 2026

Baseline `3bec409`; documentation-only follow-up. No public release or tag is authorised by this checklist.

- [ ] Confirm upstream code licence and permission for modified distribution; no licence file present in supplied archives. Review bundled manufacturer PDFs, logos and screenshots separately for redistribution permission. Preserve attribution; remove materials without permission from proposed distribution.
- [ ] Finish three-hour test on currently deployed earlier dev.3 build and record counters/logs. Intermediate checkpoint: 154 successful cycles, zero failed/partial/skipped, latest 173/173, average 7.979 s, maximum 9.777 s, interval 30 s, delay 0 ms. Elapsed time inferred from cycle count, not measured.
- [ ] Deploy combined candidate only after backup and initial test completion; check 354 expected registered entities, 187 expected enabled before optional descriptions/COP activation, and 173 requested addresses. Verify real HA metadata, lifecycle, statistics, no duplicate IDs, then run renewed sustained test.
- [ ] Verify RS232 outage entity unavailability and registry counts following restart (previously not independently confirmed).
- [ ] Physical Modbus validation or explicitly label Modbus hardware compatibility unverified; review real PyModbus version compatibility, UI and migration.
- [ ] Review HACS metadata (inherited HA 0.100.0 and HACS 0.24.0 are not validated minima), workflows, packaging, version/tag consistency and release permissions; test installation and rollback. Do not publish before clearance.
- [ ] Resolve or disclose translation gaps, provisional units, statistics/counter reset semantics and equipment applicability. Keep native read-only.
- [ ] Run all offline tests and documentation freshness check on final candidate; review logs and sanitise all published evidence.
