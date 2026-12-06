
"""Native Heliotherm TCP communication hub."""

from __future__ import annotations

import asyncio
import logging
from datetime import timedelta

from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.event import async_track_time_interval

from .native_client import NativeClient

_LOGGER = logging.getLogger(__name__)

NATIVE_PARAMETER_MAP = {
    "temp_aussen": "Temp. Aussen",
    "temp_brauchwasser": "Temp. Brauchwasser",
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
        """Read parameters through the native TCP client."""

        values = self._client.read_parameters(
            list(NATIVE_PARAMETER_MAP.values())
        )

        return {
            key: values[parameter]
            for key, parameter
            in NATIVE_PARAMETER_MAP.items()
        }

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

        async with self._refresh_lock:

            try:
                self.data = (
                    await self._hass.async_add_executor_job(
                        self.read_native_parameters
                    )
                )

                self.available = True

                _LOGGER.debug(
                    "Native Heliotherm data: %s",
                    self.data,
                )

            except Exception:
                self.available = False

                _LOGGER.exception(
                    "Native Heliotherm communication failed"
                )

            for update_callback in tuple(self._sensors):
                update_callback()

            return self.available
