
"""Native Heliotherm TCP communication hub."""

from __future__ import annotations

import asyncio
import logging
from datetime import timedelta

from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.event import async_track_time_interval

from .native_client import NativeClient

_LOGGER = logging.getLogger(__name__)


# Numerical sensors

NATIVE_SENSOR_MAP = {
    "temp_aussen": "Temp. Aussen",
    "temp_aussen_verzoegert": "Temp. Aussen verzoegert",
    "temp_brauchwasser": "Temp. Brauchwasser",
    "temp_vorlauf": "Temp. Vorlauf",
    "temp_ruecklauf": "Temp. Ruecklauf",
    "temp_eq_eintritt": "Temp. EQ_Eintritt",
    "temp_eq_austritt": "Temp. EQ_Austritt",
    "temp_sauggas": "Temp. Sauggas",
    "temp_verdampfung": "Temp. Verdampfung",
    "temp_kodensation": "Temp. Kondensation",
    "temp_heissgas": "Temp. Heissgas",
    "bar_niederdruck": "Niederdruck (bar)",
    "bar_hochdruck": "Hochdruck (bar)",
    "verdichteranforderung": "Verdichteranforderung",
    "hkr_solltemperatur": "HKR_Sollwert",
}


# Binary sensors

NATIVE_BINARY_SENSOR_MAP = {
    "on_off_heizkreispumpe": "Heizkreispumpe",
    "on_off_eq_ventilator": "EQ Pumpe (Ventilator)",
    "ww_vorrang": "Warmwasservorrang",
    "on_off_verdichter": "Verdichter",
    "on_off_stoerung": "Stoerung",
}


# Combined parameter mapping

NATIVE_PARAMETER_MAP = {
    **NATIVE_SENSOR_MAP,
    **NATIVE_BINARY_SENSOR_MAP,
}


class HaHeliothermNativeHub:
    """Read-only native Heliotherm communication hub."""

    is_native = True

    def __init__(
        self,
        hass: HomeAssistant,
        name,
        host,
        port,
        scan_interval=60,
    ):

        self._hass = hass
        self._name = name

        self._client = NativeClient(
            host=host,
            port=int(port),
            timeout=5,
        )

        self._scan_interval = timedelta(
            seconds=scan_interval
        )

        self._sensors = []
        self._unsub_interval_method = None
        self._refresh_lock = asyncio.Lock()

        self.data = {}
        self.available = False

    @property
    def name(self):
        return self._name

    def read_native_parameters(self):
        """Read and convert native heat pump parameters."""

        values = self._client.read_parameters(
            list(NATIVE_PARAMETER_MAP.values())
        )

        result = {}

        for key, parameter in NATIVE_SENSOR_MAP.items():

            if parameter in values:
                result[key] = values[parameter]

        for key, parameter in NATIVE_BINARY_SENSOR_MAP.items():

            if parameter not in values:
                continue

            value = values[parameter]

            if isinstance(value, bool):
                result[key] = "on" if value else "off"

            else:
                _LOGGER.warning(
                    "Unexpected binary value for %s: %r",
                    parameter,
                    value,
                )

        return result

    @callback
    def async_add_haheliotherm_modbus_sensor(
        self, update_callback
    ):
        """Register a sensor callback."""

        self._sensors.append(update_callback)

        if self._unsub_interval_method is None:

            self._unsub_interval_method = (
                async_track_time_interval(
                    self._hass,
                    self.async_refresh_modbus_data,
                    self._scan_interval,
                )
            )

    @callback
    def async_remove_haheliotherm_modbus_sensor(
        self, update_callback
    ):
        """Remove a sensor callback."""

        if update_callback in self._sensors:
            self._sensors.remove(update_callback)

        if not self._sensors:

            if self._unsub_interval_method:
                self._unsub_interval_method()
                self._unsub_interval_method = None

    async def async_refresh_modbus_data(
        self, _now=None
    ):
        """Refresh heat pump measurements."""

        if self._refresh_lock.locked():
            return self.available

        async with self._refresh_lock:

            try:

                self.data = (
                    await self._hass.async_add_executor_job(
                        self.read_native_parameters
                    )
                )

                self.available = bool(self.data)

                _LOGGER.debug(
                    "Native Heliotherm: %s/%s parameters "
                    "retrieved successfully",
                    len(self.data),
                    len(NATIVE_PARAMETER_MAP),
                )

                _LOGGER.debug(
                    "Native Heliotherm data: %s",
                    self.data,
                )

                if not self.available:
                    _LOGGER.warning(
                        "No native heat pump parameters received"
                    )

            except Exception:

                self.data = {}
                self.available = False

                _LOGGER.exception(
                    "Native Heliotherm communication failed"
                )

            for update_callback in tuple(self._sensors):

                try:
                    update_callback()

                except Exception:
                    _LOGGER.exception(
                        "Sensor update callback failed"
                    )

            return self.available
