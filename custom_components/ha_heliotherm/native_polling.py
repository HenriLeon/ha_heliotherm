"""Read-only catalogue polling foundation; independent of Home Assistant."""
from __future__ import annotations

import json
import time
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from threading import Lock
from types import MappingProxyType
from typing import Mapping

from .native_address_reader import read_addresses

DEFAULT_INTERVAL = 60
DEFAULT_DELAY_MS = 50
DEFAULT_TIMEOUT = 5


@dataclass(frozen=True)
class PollSettings:
    interval: int = DEFAULT_INTERVAL
    delay_ms: int = DEFAULT_DELAY_MS
    timeout: int = DEFAULT_TIMEOUT

    def __post_init__(self):
        for name, low, high in (("interval", 30, 600), ("delay_ms", 0, 500),
                                ("timeout", 2, 15)):
            value = getattr(self, name)
            if type(value) is not int or not low <= value <= high:
                raise ValueError(f"Invalid {name}: expected integer {low}–{high}")


@dataclass(frozen=True)
class Parameter:
    kind: str
    number: int
    name: str
    controller_id: str
    key: str
    legacy: bool
    entity_type: str = "sensor"
    label: str = ""
    unit: str | None = None
    default_enabled: bool = False
    value_type: str = "float"
    enum_values: tuple = ()
    possible_saturation_value: int | None = None
    applicability: str = "unknown"

    def describe(self, value, language="en"):
        if value is None:
            return None
        return next((de if language == "de" else en for code, en, de in self.enum_values
                     if code == value), f"Unknown ({value})")

    @property
    def address(self):
        return self.kind, self.number


def load_catalogue(path=None):
    """Index eligible parameters, without assuming observed US/WR flags apply elsewhere."""
    path = Path(path) if path is not None else Path(__file__).with_name("parameter_catalogue.json")
    entries = json.loads(path.read_text(encoding="utf-8"))["parameters"]
    index, addresses = {}, set()
    for entry in entries:
        kind, number = entry["type"], entry["number"]
        address = kind, number
        if kind not in ("MP", "SP") or type(number) is not int or not 0 <= number <= 999:
            raise ValueError("Invalid catalogue address")
        if address in addresses:
            raise ValueError("Duplicate catalogue address")
        addresses.add(address)
        if (address in {("SP", 8), ("SP", 14), ("SP", 286), ("SP", 415)}
                or entry.get("exposure") == "excluded_sensitive"
                or entry.get("category_proposed") == "credentials"):
            continue
        legacy = entry.get("exposure") == "existing_native_entity"
        if not legacy and (entry.get("semantic_status") != "provisional"
                           or entry.get("entity_type_proposed") not in ("sensor", "binary_sensor")):
            continue
        if entry.get("protocol_verified") is not True or entry.get("write_policy") != "read_only":
            continue
        key = entry.get("entity_key_proposed")
        if not isinstance(key, str) or not key or key in index:
            raise ValueError("Missing or duplicate eligible entity key")
        name, controller_id = entry["controller_name"], entry["controller_id"]
        if not isinstance(name, str) or not name or not isinstance(controller_id, str):
            raise ValueError("Invalid catalogue identity")
        # Only a small, equipment-independent set is enabled by default.
        default_enabled = address in {
            ("MP", 41), ("MP", 62), ("SP", 13), ("SP", 69),
            ("SP", 80), ("SP", 81), ("SP", 82),
            ("SP", 171), ("SP", 172), ("SP", 173), ("SP", 375),
        }
        index[key] = Parameter(kind, number, name, controller_id, key, legacy,
                               entry.get("entity_type_proposed") or "sensor",
                               entry.get("description_en") or name,
                               entry.get("unit_proposed"), default_enabled,
                               entry.get("value_type_proposed", "float"),
                               tuple((int(code), labels["en"], labels["de"])
                                     for code, labels in entry.get("enum_values", {}).items()),
                               entry.get("possible_saturation_value"),
                               entry.get("applicability_proposed", "unknown"))
    return MappingProxyType(index)


def select_parameters(index, extra_keys=()):
    """Always include legacy keys; extensions must be explicitly selected."""
    keys = list(dict.fromkeys([key for key, p in index.items() if p.legacy] + list(extra_keys)))
    return tuple(index[key] for key in keys)


@dataclass(frozen=True)
class PollResult:
    status: str
    values: Mapping[str, str]
    unsupported: tuple[str, ...]
    duration: float
    requested: int
    utilisation: float
    error_type: str | None = None


class NativePollingEngine:
    """Serialise sessions per engine. Caller owns scheduling and engine lifetime.

    No writes, retries, scaling or HA entity conversion. A protocol failure
    discards the entire cycle. A known invalid index affects only that point.
    """
    def __init__(self, client_factory, settings=None, *, catalogue_path=None):
        self.settings = settings or PollSettings()
        self.index = load_catalogue(catalogue_path)
        self._factory = client_factory
        self._lock = Lock()
        self._arbitration = Lock()
        self._customer_ticket = None

    @contextmanager
    def exclusive_session(self):
        """Try to own this engine's communication slot for a synchronous session.

        The caller must not perform I/O unless ownership was granted. Keep all
        I/O and cleanup inside the context, in the same worker. Non-reentrant;
        contention returns False immediately. This grants no write permission.
        """
        with self._arbitration:
            acquired = self._customer_ticket is None and self._lock.acquire(blocking=False)
        try:
            yield acquired
        finally:
            if acquired:
                self._lock.release()

    def begin_customer_wait(self):
        """Reserve priority, not the physical lock or transaction journal."""
        with self._arbitration:
            if self._customer_ticket is not None:
                raise RuntimeError('Customer request already pending')
            self._customer_ticket = object()
            return self._customer_ticket

    def try_customer_session(self, ticket):
        """Nonblocking acquisition; caller must release with end_customer_wait."""
        with self._arbitration:
            if ticket is None or ticket is not self._customer_ticket:
                raise RuntimeError('Invalid customer ticket')
            return self._lock.acquire(blocking=False)

    def end_customer_wait(self, ticket, *, acquired=False):
        with self._arbitration:
            if ticket is None or ticket is not self._customer_ticket:
                raise RuntimeError('Invalid customer ticket')
            if acquired:
                self._lock.release()
            self._customer_ticket = None

    def poll(self, extra_keys=()):
        parameters = select_parameters(self.index, extra_keys)
        requested = len(parameters)
        with self.exclusive_session() as acquired:
            if not acquired:
                return PollResult("skipped", MappingProxyType({}), (), 0, requested, 0)
            start = time.monotonic()
            values, unsupported = {}, []
            error_type = None
            try:
                hp = self._factory(self.settings.timeout)
                requests = [(p.kind, p.number, p.name) for p in parameters]
                fields = read_addresses(hp, requests, delay=self.settings.delay_ms / 1000)
                for p in parameters:
                    item = fields[p.address]
                    if item is None:
                        unsupported.append(p.key)
                        continue
                    if item["ID"] != p.controller_id:
                        raise ValueError("Controller parameter ID mismatch")
                    values[p.key] = item["VAL"]
                status = "success" if not unsupported else "partial" if values else "failed"
            except Exception as exc:
                # Never include raw responses or parameter values in diagnostics.
                status, values, unsupported = "failed", {}, []
                error_type = type(exc).__name__
            finally:
                duration = time.monotonic() - start
            return PollResult(status, MappingProxyType(values), tuple(unsupported), duration,
                              requested, 100 * duration / self.settings.interval, error_type)
