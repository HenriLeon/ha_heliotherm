# Native administrator actions

These instructions cover journal management. For current deployment evidence see the [alpha upgrade report](ALPHA_VALIDATION.md).

These actions are registered during integration setup and resolve an exact loaded native configuration entry. They require an active administrator authenticated by the Home Assistant service context; an absent or caller-supplied identity is not accepted. The explicit `confirmation` field must be the boolean `true` for provisioning and review. Modbus entries, disabled/unloaded entries and stale endpoint bindings are rejected.

## Developer tools → Actions (administrator)

Find the configuration entry ID using the template `{{ config_entry_id('sensor.example_native_write_authorisation') }}` (substitute the actual entity ID if necessary). Do not use the device ID. Inspect status first:

```yaml
action: ha_heliotherm.native_write_journal_status
data:
  config_entry_id: "<exact entry ID>"
```

Only for a deliberately selected, previously unprovisioned entry whose status is `missing`, provision explicitly:

```yaml
action: ha_heliotherm.provision_native_write_journal
data:
  config_entry_id: "<exact entry ID>"
  confirmation: true
```

Expected subsequent status: `journal_health: available`, `transaction_state: clear`, `reconciliation_required: false`, all transaction counters zero. Native write authorisation still disabled; no controller I/O. The SQLite database and durable `.provisioned` marker under `.storage` must both be retained and backed up consistently. Duplicate provisioning is rejected. A failed initialization or missing database with a marker requires investigation; do not delete the marker or retry automatically. Loss of both files or restoration of an older backup is not detectable. Endpoint binding is not authenticated physical-device identity.

Review (only when an unresolved transaction actually exists):

```yaml
action: ha_heliotherm.review_native_reconciliation
data:
  config_entry_id: "<exact entry ID>"
  confirmation: true
```

This action reads journal metadata only, returns the review token to the authenticated caller, and does not resolve or modify the transaction. An empty, missing or unhealthy journal cannot be reviewed. Never post review tokens publicly. A review does not permit any write. Actual reconciliation via a fresh controller readback remains disconnected and is not registered as a HA action.

## Historical test scope for Sprint 3B

Tests execute the actual service handlers with minimal HA/authentication/registry/schema stubs and real temporary SQLite files. This is not a running Home Assistant installation, does not verify HA UI rendering or actual user permission enforcement end-to-end, and makes no connection to a controller. Validate status, provisioning, duplicate rejection, non-admin denial, empty review rejection, polling, and persistence across a controlled reload on the real HA installation. Do not fabricate an unresolved transaction in the production journal. That early test did not cover physical writes or live reconciliation. Later builds support selected supervised customer changes.
