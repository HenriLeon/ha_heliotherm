"""HA entity previews: no transport, journal provisioning or writable controls."""
import logging

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.components.sensor import SensorEntity
from homeassistant.const import EntityCategory
from homeassistant.core import callback
from homeassistant.exceptions import HomeAssistantError
from .native_control_preview import NUMBERS, staged_configuration, preview_bounds, observed_value, deny_change, customer_limits
from .native_write_journal import Outcome, JournalBlocked
from .native_write_policy import EXTENDED_TRIAL, MIXER_DEPENDENCY, PREPARED_CUSTOMER

_LOGGER = logging.getLogger(__name__)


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
                'observed_value': self.native_value, 'preview_only': True,
                'mapping_review_required': self._parameter.number in PREPARED_CUSTOMER}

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


class NativeCustomerControl(NativeControlPreview):
    """Explicitly opted-in trial control; no optimistic value updates."""
    _attr_entity_registry_enabled_default = True

    def __init__(self, hub_name, hub, device_info, parameter, selected):
        super().__init__(hub_name, hub, device_info, parameter, selected)
        # Separate ID: do not silently promote a previously registered preview.
        self._attr_unique_id = f'{hub_name}_{parameter.key}_customer_control'
        self._attr_name = f'{hub_name} {parameter.label} (SP {parameter.number})'

    @property
    def available(self):
        dependency = MIXER_DEPENDENCY.get(self._parameter.number)
        if dependency is not None and self._hub.data.get(f'sp_{dependency:03}') != 2:
            return False
        return self.native_value is not None and getattr(self._hub,'write_runtime',None) is not None

    @property
    def extra_state_attributes(self):
        runtime = getattr(self._hub, 'write_runtime', None)
        diagnostic = getattr(runtime, 'arbitration_diagnostics', None)
        state = diagnostic() if callable(diagnostic) else {}
        return {'staged_candidate': True, 'customer_control_enabled': True,
                'observed_value': self.native_value, 'preview_only': False,
                'customer_request_pending': bool((state.get('arbitration') or {}).get('pending')),
                'runtime_operation_active': bool(state.get('worker_active'))}

    async def async_set_native_value(self, value):
        runtime = getattr(self._hub,'write_runtime',None)
        if runtime is None or not self.available:
            raise HomeAssistantError('Customer control unavailable')
        try:
            result = await runtime.async_request_change(self._parameter.number,value,context=getattr(self,'_context',None))
        except (ValueError, PermissionError, RuntimeError, OSError) as exc:
            # Do not log raw frames, credentials, endpoint or user identity.
            _LOGGER.warning("Customer SP%s request failed (%s)", self._parameter.number, type(exc).__name__)
            if isinstance(exc, JournalBlocked):
                message = "Transaction journal blocked; inspect journal before further action"
            elif isinstance(exc, TimeoutError) and str(exc) == "Customer communication wait expired":
                message = "Communication wait timed out; no new write transaction started"
            elif type(exc) is RuntimeError and str(exc) == "Customer request already pending":
                message = "Another customer request is pending; wait for its result. No new transaction started"
            elif type(exc) is RuntimeError and str(exc) == "Runtime worker closed or busy":
                message = "A runtime operation is active or the integration is closing; no new transaction started"
            elif type(exc) is RuntimeError and str(exc) == "Communication occupied":
                message = "Native communication occupied; no new transaction started"
            elif isinstance(exc, PermissionError):
                message = "Customer request not authorised"
            elif isinstance(exc, ValueError):
                message = "Customer request or configuration invalid"
            else:
                message = "Customer request failed; inspect journal before further action"
            raise HomeAssistantError(message) from exc
        if result.outcome not in (Outcome.CONFIRMED,Outcome.UNCHANGED):
            raise HomeAssistantError('Customer parameter not confirmed; inspect journal and physical controller')
        await self._hub.async_refresh_modbus_data()


class NativeWritePreviewStatus(SensorEntity):
    _attr_should_poll = False
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_native_value = 'disabled'

    def __init__(self, hub_name, device_info, selected, valid=True, runtime=None, customer=()):
        self._runtime = runtime
        self._attr_native_value = 'customer_trial' if customer else 'disabled'
        self._attr_should_poll = runtime is not None
        self._attr_device_info = device_info
        self._attr_unique_id = f'{hub_name}_native_write_preview_status'
        self._attr_name = f'{hub_name} Native write authorisation'
        self._attr_extra_state_attributes = {'configuration_valid': valid,
            'staged_parameters': sorted(selected), 'approved_parameters': sorted(customer),
            'write_authorized': False, 'customer_control_enabled': bool(customer), 'transport_connected': False,
            'authorization_scope': 'per_request_admin_trial' if customer else 'none',
            'journal_health': 'not_connected', 'reconciliation_required': None,
            'last_outcome': None, 'confirmed': None, 'uncertain': None,
            'mismatch': None, 'rejected': None, 'unchanged': None, 'reconciled': None}

    async def async_update(self):
        if self._runtime is not None:
            snapshot = await self._runtime.async_diagnostics()
            diagnostic = getattr(self._runtime, 'arbitration_diagnostics', None)
            arbitration = diagnostic() if callable(diagnostic) else {}
            self._attr_extra_state_attributes = {**self._attr_extra_state_attributes, **snapshot,
                                                 'customer_request_diagnostics': arbitration}


def build_previews(hub_name, hub, device_info, data):
    if not getattr(hub, 'is_native', False):
        return []
    try:
        preview, selected = staged_configuration(data)
    except ValueError:
        return []
    if not preview:
        return []
    return [(NativeCustomerControl if p.address[0] == 'SP' and customer_limits(data, p.number) is not None else NativeControlPreview)
            (hub_name, hub, device_info, p, selected)
            for p in hub.extra_parameters if p.address in {('SP', n) for n in NUMBERS}
            and (p.number not in (*EXTENDED_TRIAL, *PREPARED_CUSTOMER) or p.number in selected)]


def build_status(hub_name, hub, device_info, data):
    if not getattr(hub, 'is_native', False):
        return []
    try:
        preview, selected = staged_configuration(data)
    except ValueError:
        return [NativeWritePreviewStatus(hub_name, device_info, {}, False, getattr(hub, "write_runtime", None))]
    return [NativeWritePreviewStatus(hub_name, device_info, selected, runtime=getattr(hub, "write_runtime", None), customer=tuple(n for n in NUMBERS if customer_limits(data,n) is not None))] if preview else []
