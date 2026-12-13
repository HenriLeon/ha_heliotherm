# Installation and upgrade (development only)

Do not install the combined candidate on production until its release gates are satisfied. Back up Home Assistant and the complete existing `custom_components/ha_heliotherm` directory, and record the configuration and entity counts. Do not delete the existing configuration entry or edit `.storage` directly.

For an authorised local test, disable the existing integration entry, copy the complete integration directory from the selected source revision to `config/custom_components/ha_heliotherm`, restart Core, and re-enable the entry. Do not copy tools, discovery exports or private data into the integration directory. Verify the manifest, logs, original entity IDs and polling diagnostics. Rollback: disable the entry, restore the complete backup directory (not a mixture of revisions), restart and re-enable. Preserve configuration and registry backups.

For a new entry use Settings > Devices & services > Add integration > HaHeliotherm. Select the correct protocol, gateway host and port. Existing entries without a protocol field default to Modbus. A transparent serial gateway requires Native Heliotherm TCP; port 502 does not imply Modbus. Initial configuration does not establish hardware compatibility; check diagnostic results.

HACS distribution is planned, not validated for this fork. The development branch has validation-only packaging automation; see [release packaging](RELEASE_PACKAGING.md). Do not publish a release or advertise HACS support until licence and packaging checks pass. The only Core version tested so far is 2026.12.2 on the earlier native build; no older minimum is established.
