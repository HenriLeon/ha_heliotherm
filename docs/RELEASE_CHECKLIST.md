# Alpha release checklist

## Local evidence

- [x] [Native TCP with Waveshare V1.452](NATIVE_TCP.md) and [RCG Modbus](RCG_MODBUS.md) have separate setup instructions. The reference profile omits network and device identifiers.
- [x] [Installation](INSTALLATION.md) covers backups, activation, administrator checks, rollback and removal.
- [x] Windows Python 3.13 offline suites, 575-row reference check and both Node dashboard tests passed. The [packaging tests](RELEASE_PACKAGING.md) checked deterministic builds, matching version and ZIP name, fresh extraction, replacement of Sprint 14B files and byte-for-byte rollback in temporary storage.
- [x] Native recovery and energy safeguards passed simulations. Physical RCG operation remains unverified.

## Before release

- [x] Live native upgrade on Core 2026.12.2. Preflight and post-install checks passed, registry and journal preserved, dashboard 575/575. Verified rollback files without reverting the live instance.

- [ ] Validate a clean install, upgrade and rollback in an isolated Home Assistant environment. Compare entry IDs, registry, statistics, permissions, reload, logs and journal status. Check Core 2026.12.2 as the proposed minimum, htheatpump 1.3.2 and actual PyModbus compatibility. Record the PyModbus version, currently unpinned.
- [ ] Review Windows and Linux CI, hassfest and HACS checks. Confirm the final manifest version, tag, digest and archive contents.
- [ ] Verify both terminology choices independently of HA, including existing dashboards. Keep provisional placements labelled and specialist controls read-only.
- [ ] After backup, verify physical Waveshare disconnect and recovery in a maintenance window. Check unavailable states, stale buffered replies, restored polling and registry counts.
- [ ] After restoration run the final build for 20–24 hours. Review foreground and background coverage, failures, skipped polls, continuity and journal health. Preserve Brainhack and its history.
- [x] Added a [redacted feedback template](../.github/ISSUE_TEMPLATE/alpha-feedback.md) and updated [known limitations](COMPATIBILITY.md).
- [ ] Compare the final candidate with upstream, confirm distribution rights, attribution and third-party assets. Review logs and evidence for private information before sharing.
- [ ] Prepare a prerelease for review only after clearance. Publication needs separate approval.
