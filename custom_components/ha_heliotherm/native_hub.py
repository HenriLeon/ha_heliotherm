"""Home Assistant lifecycle adapter for read-only native polling."""
from __future__ import annotations

import asyncio
import logging
import math
from time import monotonic
from datetime import datetime, timedelta, timezone

from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.event import async_track_time_interval

from .native_client import NativeTcpHeatpump
from .native_efficiency import ELECTRICAL_TOTALS
from .native_polling import NativePollingEngine, PollSettings
from .native_write_runtime import NativeWriteRuntime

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


def convert_legacy_values(values):
    """Convert known legacy points without changing keys or units."""
    result = {}
    for key, raw in values.items():
        if key not in NATIVE_PARAMETER_MAP:
            continue
        if key == "verdichteranforderung":
            try:
                value = int(raw)
                if value >= 0:
                    result[key] = value
            except (TypeError, ValueError):
                pass
            continue
        if key in NATIVE_BINARY_SENSOR_MAP:
            if raw in ("0", "1"):
                value = raw == "1"
                result[key] = "on" if value else "off"
            continue
        try:
            value = float(raw)
            if math.isfinite(value):
                result[key] = value
        except (TypeError, ValueError):
            continue
    return result


class HaHeliothermNativeHub:
    """Manage a single in-flight polling task and its lifecycle."""

    is_native = True

    def __init__(self, hass: HomeAssistant, name, engine: NativePollingEngine):
        self._hass = hass
        self._name = name
        self._engine = engine
        self._scan_interval = timedelta(seconds=engine.settings.interval)
        self._sensors = []
        self._extra_subscriptions = {}
        self._unsub_interval_method = None
        self._active_task = None
        self._closed = False
        self.data = {}
        self.available = False
        self.diagnostics = {
            "poll_status": "not_started", "poll_duration": None,
            "poll_average_duration": None, "poll_max_duration": None,
            "poll_utilisation": None, "poll_requested": 0, "poll_received": 0,
            "poll_successes": 0, "poll_partials": 0, "poll_failures": 0,
            "poll_skipped": 0, "poll_last_success": None,
            "poll_runtime_started": datetime.now(timezone.utc).isoformat(),
            "poll_last_complete": None, "poll_max_complete_gap": None,
            "poll_incomplete_streak": 0, "poll_max_incomplete_streak": 0,
            "poll_overlap_skips": 0, "poll_engine_skips": 0,
            "unsupported_addresses": [], "conversion_failure_addresses": [],
            "poll_error_type": None,
        }
        self._duration_sum = 0.0
        self._last_complete_tick = None
        self.write_runtime = None
        self.background = None

    def enable_background(self):
        from .native_background import Background
        self.background = Background(self._engine)

    @classmethod
    def create(cls, hass, name, host, port, settings: PollSettings):
        """Load catalogue and create the engine in an executor thread."""
        # pySerial socket URLs require brackets around IPv6 literals.
        address = f"[{host}]" if ":" in host and not host.startswith("[") else host
        def factory(timeout):
            return NativeTcpHeatpump(f"socket://{address}:{int(port)}", timeout=timeout)
        return cls(hass, name, NativePollingEngine(factory, settings))

    def configure_write_runtime(self, entry_id, host, port):
        """Attach disabled runtime; does not open or create storage."""
        self.write_runtime = NativeWriteRuntime.create(self._hass, entry_id, host, port, engine=self._engine)

    @property
    def name(self):
        return self._name

    @property
    def extra_parameters(self):
        return tuple(p for p in self._engine.index.values() if not p.legacy)

    @property
    def parameter_index(self):
        return self._engine.index

    @callback
    def async_add_parameter_sensor(self, key, update_callback):
        self.async_add_parameter_sensors((key,), update_callback)

    @callback
    def async_add_parameter_sensors(self, keys, update_callback):
        """Subscribe one entity to multiple optional points atomically."""
        if self._closed:
            return
        keys = tuple(dict.fromkeys(keys))
        if not keys or any(key not in self._engine.index or self._engine.index[key].legacy for key in keys):
            raise ValueError("Invalid extra parameter")
        self._extra_subscriptions[update_callback] = keys
        self.async_add_haheliotherm_modbus_sensor(update_callback)

    @callback
    def async_remove_parameter_sensor(self, update_callback):
        self._extra_subscriptions.pop(update_callback, None)
        self.async_remove_haheliotherm_modbus_sensor(update_callback)

    @callback
    def async_add_haheliotherm_modbus_sensor(self, update_callback):
        if self._closed:
            return
        self._sensors.append(update_callback)
        if self._unsub_interval_method is None:
            self._unsub_interval_method = async_track_time_interval(
                self._hass, self.async_refresh_modbus_data, self._scan_interval)

    @callback
    def async_remove_haheliotherm_modbus_sensor(self, update_callback):
        if update_callback in self._sensors:
            self._sensors.remove(update_callback)
        if not self._sensors:
            self._stop_timer()

    def _stop_timer(self):
        if self._unsub_interval_method is not None:
            self._unsub_interval_method()
            self._unsub_interval_method = None

    def _notify(self):
        if not self._closed:
            for callback_fn in tuple(self._sensors):
                try:
                    callback_fn()
                except Exception:
                    _LOGGER.exception("Native sensor callback failed")

    def _record_completion(self, complete):
        """Track full responses separately from partial communication."""
        d = self.diagnostics
        if not complete:
            d["poll_incomplete_streak"] += 1
            d["poll_max_incomplete_streak"] = max(
                d["poll_incomplete_streak"], d["poll_max_incomplete_streak"])
            return
        tick = monotonic()
        if self._last_complete_tick is not None:
            d["poll_max_complete_gap"] = max(
                d["poll_max_complete_gap"] or 0, tick - self._last_complete_tick)
        self._last_complete_tick = tick
        d["poll_last_complete"] = d["poll_last_success"].isoformat()
        d["poll_incomplete_streak"] = 0

    async def _poll_once(self):
        try:
            keys = tuple(dict.fromkeys(key for keys in self._extra_subscriptions.values() for key in keys))
            result = await self._hass.async_add_executor_job(self._engine.poll, keys)
            if result.status == "skipped":
                self.diagnostics["poll_engine_skips"] += 1
                self.diagnostics["poll_skipped"] += 1
                return self.available
            values = convert_legacy_values(result.values)
            for key in keys:
                if key not in result.values:
                    continue
                raw = result.values[key]
                parameter = self._engine.index[key]
                if parameter.entity_type == "binary_sensor":
                    if raw in ("0", "1"):
                        values[key] = raw == "1"
                else:
                    try:
                        value = int(raw) if parameter.value_type == "integer" else float(raw)
                        # A reset can report zero. Negative consumption totals must
                        # never reach Recorder as a new meter cycle.
                        if parameter.address in ELECTRICAL_TOTALS and value < 0:
                            continue
                        if math.isfinite(value):
                            values[key] = value
                    except (TypeError, ValueError):
                        pass
            def addresses(keys):
                return sorted(f"{self._engine.index[key].kind} {self._engine.index[key].number}"
                              for key in keys)
            self.diagnostics.update(
                unsupported_addresses=addresses(result.unsupported),
                conversion_failure_addresses=addresses(set(result.values) - set(values)),
                poll_error_type=result.error_type,
            )
            status = result.status
            if status in ("success", "partial") and len(values) != result.requested:
                status = "partial" if values else "failed"
            if status == "failed":
                values = {}
            self.data = values
            self.available = bool(values)
            d = self.diagnostics
            counter = {"success": "poll_successes", "partial": "poll_partials", "failed": "poll_failures"}[status]
            d[counter] += 1
            self._duration_sum += result.duration
            count = d["poll_successes"] + d["poll_partials"] + d["poll_failures"]
            d.update(poll_status=status, poll_duration=result.duration,
                     poll_average_duration=self._duration_sum / count,
                     poll_max_duration=max(d["poll_max_duration"] or 0, result.duration),
                     poll_utilisation=result.utilisation, poll_requested=result.requested,
                     poll_received=len(values))
            if self.available:
                d["poll_last_success"] = datetime.now(timezone.utc)
            self._record_completion(status == "success" and self.available)
            if self.background and self._sensors and status == "success" and not self._closed:
                try:
                    await self.background.refresh(self._hass, set(keys), result.duration)
                except Exception as exc:
                    self.background.stats["failed_batches"] += 1
                    self.background.stats["last_error"] = type(exc).__name__
            if status == "failed":
                _LOGGER.warning("Native polling failed (%s)", result.error_type or "no valid values")
            if result.utilisation > 70:
                _LOGGER.debug("Native polling utilisation %.1f%% exceeds 70%%", result.utilisation)
            return self.available
        except Exception as exc:
            self.diagnostics.update(unsupported_addresses=[], conversion_failure_addresses=[],
                                    poll_error_type=type(exc).__name__)
            self.data = {}
            self.available = False
            self.diagnostics["poll_status"] = "failed"
            self.diagnostics["poll_failures"] += 1
            self._record_completion(False)
            self.diagnostics["poll_received"] = 0
            _LOGGER.exception("Native polling adapter failed")
            return False
        finally:
            if not self.available and self.background is not None:
                self.background.invalidate()
            self._notify()

    async def async_refresh_modbus_data(self, _now=None):
        if self._closed:
            return False
        if self._active_task is not None and not self._active_task.done():
            self.diagnostics["poll_overlap_skips"] += 1
            self.diagnostics["poll_skipped"] += 1
            self._notify()
            return self.available
        # Shield the task from cancellation of the interval/setup caller.
        self._active_task = asyncio.create_task(self._poll_once())
        return await asyncio.shield(self._active_task)

    async def async_shutdown(self):
        """Stop scheduling and wait for the worker before a normal reload."""
        self._closed = True
        self._stop_timer()
        schedule = getattr(self, "_schedule_task", None)
        if schedule is not None:
            await asyncio.shield(asyncio.gather(schedule, return_exceptions=True))
        if self._active_task is not None:
            await asyncio.shield(self._active_task)
        if self.write_runtime is not None:
            await self.write_runtime.async_shutdown()
        self._sensors.clear()
        self._extra_subscriptions.clear()
