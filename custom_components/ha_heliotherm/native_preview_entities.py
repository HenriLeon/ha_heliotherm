"""HA entity previews: no transport, journal provisioning or writable controls."""
from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.components.sensor import SensorEntity
from homeassistant.const import EntityCategory
from homeassistant.core import callback
from homeassistant.exceptions import HomeAssistantError
from .native_control_preview import NUMBERS, staged_configuration, preview_bounds, observed_value, deny_change


class NativeControlPreview(NumberEntity):
    _attr_should_poll = False
    _attr_entity_registry_enabled_default = False
    _attr_mode = NumberMode.BOX
    _attr_available = False  # Never advertise a writable control in this sprint.

    def __init__(self, hub_name, hub, device_info, parameter, selected):
        self._hub = hub
        self._parameter = parameter
        self._staged = parameter.number in selected
        self._attr_device_info = device_info
        self._attr_unique_id = f'{hub_name}_{parameter.key}_control_preview'
        self._attr_name = f'{hub_name} {parameter.label} control preview (SP {parameter.number})'
        self._attr_native_unit_of_measurement = parameter.unit
        self._attr_native_min_value, self._attr_native_max_value, self._attr_native_step = preview_bounds(parameter.number, selected)

    @property
    def native_value(self):
        if not self._hub.available:
            return None
        return observed_value(self._parameter.number, self._hub.data.get(self._parameter.key))

    @property
    def extra_state_attributes(self):
        return {'staged_candidate': self._staged, 'write_authorized': False,
                'observed_value': self.native_value, 'preview_only': True}

    async def async_set_native_value(self, value):
        try:
            runtime = getattr(self._hub, "write_runtime", None)
            if runtime is not None:
                await runtime.async_request_change(self._parameter.number, value)
            deny_change(self._parameter.number, value)
        except PermissionError as exc:
            raise HomeAssistantError('Native writes are disabled') from exc

    async def async_added_to_hass(self):
        self._hub.async_add_parameter_sensor(self._parameter.key, self._updated)

    async def async_will_remove_from_hass(self):
        self._hub.async_remove_parameter_sensor(self._updated)

    @callback
    def _updated(self):
        self.async_write_ha_state()


class NativeWritePreviewStatus(SensorEntity):
    _attr_should_poll = False
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_native_value = 'disabled'

    def __init__(self, hub_name, device_info, selected, valid=True, runtime=None):
        self._runtime = runtime
        self._attr_should_poll = runtime is not None
        self._attr_device_info = device_info
        self._attr_unique_id = f'{hub_name}_native_write_preview_status'
        self._attr_name = f'{hub_name} Native write authorisation'
        self._attr_extra_state_attributes = {'configuration_valid': valid,
            'staged_parameters': sorted(selected), 'approved_parameters': [],
            'write_authorized': False, 'transport_connected': False,
            'journal_health': 'not_connected', 'reconciliation_required': None,
            'last_outcome': None, 'confirmed': None, 'uncertain': None,
            'mismatch': None, 'rejected': None, 'unchanged': None, 'reconciled': None}

    async def async_update(self):
        if self._runtime is not None:
            snapshot = await self._runtime.async_diagnostics()
            self._attr_extra_state_attributes = {**self._attr_extra_state_attributes, **snapshot}


def build_previews(hub_name, hub, device_info, data):
    if not getattr(hub, 'is_native', False):
        return []
    try:
        preview, selected = staged_configuration(data)
    except ValueError:
        return []
    if not preview:
        return []
    return [NativeControlPreview(hub_name, hub, device_info, p, selected)
            for p in hub.extra_parameters if p.address in {('SP', n) for n in NUMBERS}]


def build_status(hub_name, hub, device_info, data):
    if not getattr(hub, 'is_native', False):
        return []
    try:
        preview, selected = staged_configuration(data)
    except ValueError:
        return [NativeWritePreviewStatus(hub_name, device_info, {}, False, getattr(hub, "write_runtime", None))]
    return [NativeWritePreviewStatus(hub_name, device_info, selected, runtime=getattr(hub, "write_runtime", None))] if preview else []
