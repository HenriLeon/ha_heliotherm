
"""Binary sensors for Heliotherm heat pumps."""

from typing import Optional

from homeassistant.const import CONF_NAME
from homeassistant.core import callback
from homeassistant.components.binary_sensor import (
    BinarySensorEntity,
)

from .const import (
    ATTR_MANUFACTURER,
    DOMAIN,
    BINARYSENSOR_TYPES,
    HaHeliothermBinarySensorEntityDescription,
)

from .native_hub import NATIVE_BINARY_SENSOR_MAP
from .native_applicability import applicability_attributes
from .native_terms import display


async def async_setup_entry(
    hass, entry, async_add_entities
):
    """Set up Heliotherm binary sensors."""

    hub_name = entry.data[CONF_NAME]
    hub = hass.data[DOMAIN][hub_name]["hub"]

    device_info = {
        "identifiers": {(DOMAIN, hub_name)},
        "name": hub_name,
        "manufacturer": ATTR_MANUFACTURER,
    }

    entities = []

    for sensor_description in BINARYSENSOR_TYPES.values():

        if getattr(hub, "is_native", False):

            if (
                sensor_description.key
                not in NATIVE_BINARY_SENSOR_MAP
            ):
                continue

        sensor = HaHeliothermModbusBinarySensor(
            hub_name,
            hub,
            device_info,
            sensor_description,
        )

        entities.append(sensor)

    if getattr(hub, "is_native", False):
        entities.extend(NativeCatalogueBinarySensor(hub_name, hub, device_info, p)
                        for p in hub.extra_parameters if p.entity_type == "binary_sensor")

    async_add_entities(entities)

    return True


class HaHeliothermModbusBinarySensor(BinarySensorEntity):
    """Representation of a Heliotherm binary sensor."""

    def __init__(
        self,
        platform_name,
        hub,
        device_info,
        description: HaHeliothermBinarySensorEntityDescription,
    ):

        self._platform_name = platform_name
        self._attr_device_info = device_info
        self._hub = hub
        self.entity_description = description

    async def async_added_to_hass(self):
        """Register callbacks."""

        if getattr(self._hub, "is_native", False):
            self._update_state()

        self._hub.async_add_haheliotherm_modbus_sensor(
            self._modbus_data_updated
        )

    async def async_will_remove_from_hass(self):
        """Remove callbacks."""

        self._hub.async_remove_haheliotherm_modbus_sensor(
            self._modbus_data_updated
        )

    @callback
    def _modbus_data_updated(self):

        self._update_state()
        self.async_write_ha_state()

    @callback
    def _update_state(self):

        key = self.entity_description.key

        if key in self._hub.data:

            self._attr_is_on = (
                self._hub.data[key] == "on"
            )

        elif getattr(self._hub, "is_native", False):

            self._attr_is_on = None

    @property
    def name(self):
        if getattr(self._hub, "is_native", False):
            parameter = self._hub.parameter_index[self.entity_description.key]
            return f"{self._platform_name} {display(parameter, self._hub)}"

        return (
            f"{self._platform_name} "
            f"{self.entity_description.name}"
        )

    @property
    def extra_state_attributes(self):
        if not getattr(self._hub, "is_native", False):
            return super().extra_state_attributes
        p = self._hub.parameter_index[self.entity_description.key]
        return {"heliotherm_address": f"{p.kind}{p.number}"}

    @property
    def unique_id(self) -> Optional[str]:

        return (
            f"{self._platform_name}_"
            f"{self.entity_description.key}"
        )

    @property
    def available(self):
        """Return binary sensor availability."""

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

        return self._hub.data.get(
            self.entity_description.key
        )


class NativeCatalogueBinarySensor(BinarySensorEntity):
    """Read-only binary catalogue point."""
    _attr_should_poll = False

    def __init__(self, hub_name, hub, device_info, parameter):
        self._hub = hub
        self._parameter = parameter
        self._attr_device_info = device_info
        self._attr_unique_id = f"{hub_name}_{parameter.key}"
        self._attr_name = f"{hub_name} {display(parameter, hub)}"
        self._attr_entity_registry_enabled_default = parameter.default_enabled

    @property
    def available(self):
        return self._hub.available and self._parameter.key in self._hub.data

    @property
    def is_on(self):
        return self._hub.data.get(self._parameter.key)

    @property
    def extra_state_attributes(self):
        attrs = applicability_attributes(self._parameter, self._hub.data if self._hub.available else {})
        attrs["heliotherm_address"] = f"{self._parameter.kind}{self._parameter.number}"
        return attrs

    async def async_added_to_hass(self):
        self._hub.async_add_parameter_sensor(self._parameter.key, self._updated)

    async def async_will_remove_from_hass(self):
        self._hub.async_remove_parameter_sensor(self._updated)

    @callback
    def _updated(self):
        self.async_write_ha_state()
