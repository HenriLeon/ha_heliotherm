from .native_applicability import applicability_attributes
from .native_terms import display
from .native_efficiency import CALCULATIONS, ELECTRICAL_TOTALS
from .native_hub import NATIVE_PARAMETER_MAP
from homeassistant.const import CONF_NAME, EntityCategory
from homeassistant.core import callback
from homeassistant.components.sensor import SensorEntity, SensorDeviceClass, SensorStateClass
from homeassistant.components.input_number import *
import logging
from typing import Optional, Dict, Any


import homeassistant.util.dt as dt_util

from .const import (
    ATTR_MANUFACTURER,
    DOMAIN,
    SENSOR_TYPES,
    HaHeliothermSensorEntityDescription,
)

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(hass, entry, async_add_entities):
    hub_name = entry.data[CONF_NAME]
    hub = hass.data[DOMAIN][hub_name]["hub"]

    device_info = {
        "identifiers": {(DOMAIN, hub_name)},
        "name": hub_name,
        "manufacturer": ATTR_MANUFACTURER,
    }

    entities = []
    for sensor_description in SENSOR_TYPES.values():

        if getattr(hub, "is_native", False):
            if sensor_description.key not in NATIVE_PARAMETER_MAP:
                continue

        sensor = HaHeliothermModbusSensor(
            hub_name,
            hub,
            device_info,
            sensor_description,
        )
        entities.append(sensor)

    if getattr(hub, "is_native", False):
        if getattr(hub, "background", None):
            from homeassistant.helpers import entity_registry as er
            registry = er.async_get(hass)
            for code, p in hub.background.points.items():
                if p.legacy:
                    continue
                if p.key in hub.parameter_index:
                    eid = registry.async_get_entity_id(p.entity_type, DOMAIN, f"{hub_name}_{p.key}")
                    registered = registry.async_get(eid) if eid else None
                    if (registered and not registered.disabled_by) or (not registered and p.default_enabled):
                        continue
                entities.append(BackgroundReading(hub_name, hub, device_info, code, p))
        entities.extend(NativeCatalogueSensor(hub_name, hub, device_info, p)
                        for p in hub.extra_parameters if p.entity_type == "sensor")
        entities.extend(NativeDescriptionSensor(hub_name, hub, device_info, p)
                        for p in hub.extra_parameters if p.enum_values)
        entities.append(NativeDescriptionSensor(hub_name, hub, device_info,
                                                hub.parameter_index["verdichteranforderung"]))
        entities.extend(NativeCalculatedSensor(hub_name, hub, device_info, c)
                        for c in CALCULATIONS if all(k in hub.parameter_index for k in c.sources))
        from .native_preview_entities import build_status
        entities.extend(build_status(hub_name, hub, device_info, entry.data))
        entities.extend(NativePollingDiagnostic(hub_name, hub, device_info, key, label, unit)
                        for key, label, unit in NATIVE_DIAGNOSTICS)

    async_add_entities(entities)
    return True


class HaHeliothermModbusSensor(SensorEntity):
    """Representation of an Heliotherm Modbus sensor."""

    def __init__(
        self,
        platform_name,
        hub,
        device_info,
        description: HaHeliothermSensorEntityDescription,
    ):
        """Initialize the sensor."""
        self._platform_name = platform_name
        self._attr_device_info = device_info
        self._hub = hub
        self.entity_description: HaHeliothermSensorEntityDescription = description

    async def async_added_to_hass(self):
        """Register callbacks."""
        self._hub.async_add_haheliotherm_modbus_sensor(self._modbus_data_updated)

    async def async_will_remove_from_hass(self) -> None:
        self._hub.async_remove_haheliotherm_modbus_sensor(self._modbus_data_updated)

    @callback
    def _modbus_data_updated(self):
        self.async_write_ha_state()

    @property
    def name(self):
        """Return the translated parameter name for native entities."""
        if getattr(self._hub, "is_native", False):
            parameter = self._hub.parameter_index[self.entity_description.key]
            return f"{self._platform_name} {display(parameter, self._hub)}"
        return f"{self._platform_name} {self.entity_description.name}"

    @property
    def unique_id(self) -> Optional[str]:
        return f"{self._platform_name}_{self.entity_description.key}"

    @property
    def extra_state_attributes(self):
        if not getattr(self._hub, "is_native", False):
            return super().extra_state_attributes
        p = self._hub.parameter_index[self.entity_description.key]
        return {"heliotherm_address": f"{p.kind}{p.number}"}

    @property
    def available(self):
        """Return whether the sensor is available."""

        if getattr(self._hub, "is_native", False):

            return (
                self._hub.available
                and self.entity_description.key
                in self._hub.data
            )

        return super().available

    @property
    def should_poll(self):
        """Native sensors are updated by the hub."""

        if getattr(self._hub, "is_native", False):
            return False

        return super().should_poll

    @property
    def native_value(self):
        """Return the state of the sensor."""
        return (
            self._hub.data[self.entity_description.key]
            if self.entity_description.key in self._hub.data
            else None
        )


NATIVE_DIAGNOSTICS = (
    ("poll_status", "Polling status", None),
    ("poll_duration", "Last polling duration", "s"),
    ("poll_average_duration", "Average polling duration", "s"),
    ("poll_max_duration", "Maximum polling duration", "s"),
    ("poll_utilisation", "Polling utilisation", "%"),
    ("poll_requested", "Requested parameters", None),
    ("poll_received", "Received valid parameters", None),
    ("poll_successes", "Successful polling cycles", None),
    ("poll_partials", "Partial polling cycles", None),
    ("poll_failures", "Failed polling cycles", None),
    ("poll_skipped", "Skipped polling cycles", None),
    ("poll_last_success", "Last successful communication", None),
    ("poll_runtime_started", "Polling runtime started", None),
    ("poll_last_complete", "Last complete poll", None),
    ("poll_max_complete_gap", "Maximum complete poll gap", "s"),
    ("poll_incomplete_streak", "Consecutive incomplete polls", None),
    ("poll_max_incomplete_streak", "Maximum consecutive incomplete polls", None),
    ("poll_overlap_skips", "Polling overlap skips", None),
    ("poll_engine_skips", "Polling engine skips", None),
)


class NativePollingDiagnostic(SensorEntity):
    """Local diagnostics remain available when the heat pump is offline."""
    _attr_should_poll = False
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, hub_name, hub, device_info, key, label, unit):
        self._hub = hub
        self._key = key
        self._attr_device_info = device_info
        self._attr_unique_id = f"{hub_name}_native_{key}"
        self._attr_name = f"{hub_name} {label}"
        self._attr_native_unit_of_measurement = unit
        if key in ("poll_last_success", "poll_runtime_started", "poll_last_complete"):
            self._attr_device_class = SensorDeviceClass.TIMESTAMP

    @property
    def extra_state_attributes(self):
        if self._key != "poll_status":
            return None
        attrs = {key: self._hub.diagnostics[key] for key in (
            "unsupported_addresses", "conversion_failure_addresses", "poll_error_type")}
        attrs["parameter_language"] = getattr(self._hub, "parameter_language", "en")
        if self._hub.background:
            attrs["background"] = self._hub.background.diagnostics()
        return attrs

    @property
    def native_value(self):
        value = self._hub.diagnostics[self._key]
        if self._key in ("poll_runtime_started", "poll_last_complete") and value:
            from datetime import datetime
            return datetime.fromisoformat(value)
        return round(value, 3) if isinstance(value, float) else value

    async def async_added_to_hass(self):
        self._hub.async_add_haheliotherm_modbus_sensor(self._updated)

    async def async_will_remove_from_hass(self):
        self._hub.async_remove_haheliotherm_modbus_sensor(self._updated)

    @callback
    def _updated(self):
        self.async_write_ha_state()


class BackgroundReading(SensorEntity):
    """A read-only slow channel. Never subscribe this point to the fast cycle."""
    _attr_should_poll = False

    def __init__(self, hub_name, hub, device_info, code, p):
        self._hub, self._code, self._point = hub, code, p
        self._attr_device_info = device_info
        self._attr_unique_id = f"{hub_name}_catalogue_{code}"
        self._attr_name = f"{hub_name} {display(p, hub)}"
        self._attr_native_unit_of_measurement = p.unit
        self._attr_extra_state_attributes = {"heliotherm_address": code, "background_reading": True}

    @property
    def available(self):
        return self._hub.available and (self._hub.background.fresh(self._code)
                                        or self._point.key in self._hub.data)

    @property
    def native_value(self):
        return self._hub.data.get(self._point.key, self._hub.background.values.get(self._code))

    async def async_added_to_hass(self):
        self._hub.async_add_haheliotherm_modbus_sensor(self._updated)

    async def async_will_remove_from_hass(self):
        self._hub.async_remove_haheliotherm_modbus_sensor(self._updated)

    @callback
    def _updated(self):
        self.async_write_ha_state()


class NativeCatalogueSensor(SensorEntity):
    """Read-only catalogue value; optional points are registry-disabled by default."""
    _attr_should_poll = False

    def __init__(self, hub_name, hub, device_info, parameter):
        self._hub = hub
        self._parameter = parameter
        self._attr_device_info = device_info
        self._attr_unique_id = f"{hub_name}_{parameter.key}"
        self._attr_name = f"{hub_name} {display(parameter, hub)}"
        self._attr_entity_registry_enabled_default = parameter.default_enabled
        self._attr_native_unit_of_measurement = parameter.unit
        # Only explicitly selected electrical totals are statistical energy meters.
        classes = {"°C": SensorDeviceClass.TEMPERATURE, "bar": SensorDeviceClass.PRESSURE,
                   "kWh": SensorDeviceClass.ENERGY, "W": SensorDeviceClass.POWER,
                   "kW": SensorDeviceClass.POWER, "V": SensorDeviceClass.VOLTAGE,
                   "A": SensorDeviceClass.CURRENT, "Hz": SensorDeviceClass.FREQUENCY}
        if parameter.unit in classes:
            self._attr_device_class = classes[parameter.unit]
        if parameter.address in ELECTRICAL_TOTALS and parameter.unit == "kWh":
            self._attr_state_class = SensorStateClass.TOTAL_INCREASING
        elif parameter.address in {("MP", 83), ("MP", 89)}:
            self._attr_state_class = SensorStateClass.MEASUREMENT

    @property
    def available(self):
        return self._hub.available and self._parameter.key in self._hub.data

    @property
    def native_value(self):
        return self._hub.data.get(self._parameter.key)

    @property
    def extra_state_attributes(self):
        limit = self._parameter.possible_saturation_value
        attrs = applicability_attributes(self._parameter, self._hub.data if self._hub.available else {})
        if type(self) is NativeCatalogueSensor:
            attrs["heliotherm_address"] = f"{self._parameter.kind}{self._parameter.number}"
        if limit is not None:
            value = self.native_value if self.available else None
            attrs.update(possible_saturation=None if value is None else value == limit,
                         observed_saturation_candidate=limit)
        return attrs

    async def async_added_to_hass(self):
        self._hub.async_add_parameter_sensor(self._parameter.key, self._updated)

    async def async_will_remove_from_hass(self):
        self._hub.async_remove_parameter_sensor(self._updated)

    @callback
    def _updated(self):
        self.async_write_ha_state()


class NativeDescriptionSensor(NativeCatalogueSensor):
    """Text representation of a shared numeric reading, without extra requests."""

    def __init__(self, hub_name, hub, device_info, parameter):
        super().__init__(hub_name, hub, device_info, parameter)
        self._attr_unique_id = f"{hub_name}_{parameter.key}_description"
        self._attr_name = f"{hub_name} {display(parameter, hub, 'description')}"
        self._attr_entity_registry_enabled_default = parameter.legacy or parameter.address == ("SP", 13)
        self._attr_native_unit_of_measurement = None
        self._attr_device_class = None
        self._attr_state_class = None

    @property
    def native_value(self):
        return self._parameter.describe(self._hub.data.get(self._parameter.key))

    @property
    def extra_state_attributes(self):
        value = self._hub.data.get(self._parameter.key)
        return {**super().extra_state_attributes, "code": value,
                "description_de": self._parameter.describe(value, "de"),
                "description_en": self._parameter.describe(value, "en")}

    async def async_added_to_hass(self):
        if self._parameter.legacy:
            self._hub.async_add_haheliotherm_modbus_sensor(self._updated)
        else:
            await super().async_added_to_hass()

    async def async_will_remove_from_hass(self):
        if self._parameter.legacy:
            self._hub.async_remove_haheliotherm_modbus_sensor(self._updated)
        else:
            await super().async_will_remove_from_hass()


class NativeCalculatedSensor(SensorEntity):
    """Optional calculation with shared subscriptions and no hardware writes."""
    _attr_should_poll = False
    _attr_entity_registry_enabled_default = False

    def __init__(self, hub_name, hub, device_info, calculation):
        self._hub = hub
        self._calculation = calculation
        self._attr_device_info = device_info
        self._attr_unique_id = f"{hub_name}_native_{calculation.key}"
        self._attr_name = f"{hub_name} {calculation.label}"
        self._attr_native_unit_of_measurement = calculation.unit
        if calculation.instantaneous:
            self._attr_state_class = SensorStateClass.MEASUREMENT

    @property
    def native_value(self):
        return self._calculation.calculate(self._hub.data) if self._hub.available else None

    @property
    def available(self):
        return self.native_value is not None

    @property
    def extra_state_attributes(self):
        return {"source_parameters": [f"{self._hub.parameter_index[k].kind} {self._hub.parameter_index[k].number}" for k in self._calculation.sources],
                "calculation_scope": "current_poll" if self._calculation.instantaneous else "controller_counter_period_unverified"}

    async def async_added_to_hass(self):
        self._hub.async_add_parameter_sensors(self._calculation.sources, self._updated)

    async def async_will_remove_from_hass(self):
        self._hub.async_remove_parameter_sensor(self._updated)

    @callback
    def _updated(self):
        self.async_write_ha_state()
