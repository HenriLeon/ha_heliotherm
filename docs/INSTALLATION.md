# Installation and upgrade (development only)

[Manufacturer documentation](MANUFACTURER_DOCUMENTATION.md)

Choose the guide for the installed gateway. Both types can use port 502.

| Gateway | Setup |
| --- | --- |
| Transparent RS232 server | [Native TCP and Waveshare settings](NATIVE_TCP.md) |
| RCG | [Modbus TCP](RCG_MODBUS.md) |

Do not install the combined candidate on production until its release gates are satisfied. Back up Home Assistant and the complete existing `custom_components/ha_heliotherm` directory, and record the configuration and entity counts. Do not delete the existing configuration entry or edit `.storage` directly.

## Install or upgrade

1. Save the current version, archive digest, dashboard resources, entity IDs and enabled counts. Pause dependent automations. For an existing native entry check journal status before disabling it. Stop if a transaction is unresolved. Back up the journal database and provisioning marker consistently with the HA configuration.
2. Disable the existing entry for an upgrade. Extract the [local ZIP](RELEASE_PACKAGING.md) into a new empty staging directory outside `custom_components`. Check that `manifest.json` is directly inside it. Dashboard resources are separate.
3. Move the entire old component directory to a private backup outside `custom_components`. Place the staged directory at `config/custom_components/ha_heliotherm`. Check that there is exactly one level between `custom_components` and the manifest. Restart Core and re-enable the existing entry.
4. For a fresh install follow the appropriate gateway guide. For an upgrade compare entity IDs, counts, history, dashboard links and availability with the baseline. Check logs, polling and any provisioned journal before resuming automations.

## Rollback

Disable the entry, move the failed component out and restore the complete previous directory and matching dashboard resources. Restart Core and re-enable the entry. Repeat the checks above. Keep the current journal intact. If configuration or journal state is incompatible, leave controls disabled and investigate before restoring any older data. Restoring files cannot undo a controller change.

## Uninstall

For temporary removal disable the entry. For permanent removal first keep a full backup, resolve pending transactions and detach dependent automations and cards. Remove the intended entry through Devices & services. Only after the last entry is removed, move the component directory out of `custom_components`, remove unused dashboard resources and restart Core. Retain private backups and Brainhack history.

## New entries

For a new entry use Settings > Devices & services > Add integration > HaHeliotherm. Select the correct protocol, gateway host and port. Existing entries without a protocol field default to Modbus. A transparent serial gateway requires Native Heliotherm TCP; port 502 does not imply Modbus. Initial configuration does not establish hardware compatibility; check diagnostic results.

HACS distribution is planned, not validated for this fork. The development branch has validation-only packaging automation; see [release packaging](RELEASE_PACKAGING.md). Do not publish a release or advertise HACS support until licence and packaging checks pass. The [live alpha upgrade](ALPHA_VALIDATION.md) passed on Core 2026.12.2. Older versions remain unverified.
