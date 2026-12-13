"""Offline-only transaction model. No real transport or HA integration."""
from dataclasses import dataclass
from decimal import Decimal
from enum import StrEnum
from pathlib import Path
import sys

# Import only the standalone policy, not HA's integration initializer.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'custom_components/ha_heliotherm'))
from native_write_policy import validate_candidate, validate_installation_candidate


class Outcome(StrEnum):
    REJECTED = 'rejected'
    UNCHANGED = 'unchanged'
    CONFIRMED = 'confirmed'
    MISMATCH = 'mismatch'
    UNCERTAIN = 'uncertain'


@dataclass(frozen=True)
class Result:
    outcome: Outcome
    previous: Decimal | None = None
    requested: Decimal | None = None
    observed: Decimal | None = None
    reason: str = ''


class FakeController:
    """In-memory values and deterministic fault injection; never opens a socket."""
    def __init__(self, values, fault=None):
        self.values = dict(values)
        self.fault = fault
        self.events = []

    def read(self, address, *, after_write=False):
        self.events.append(('readback' if after_write else 'read', address))
        if self.fault == ('readback' if after_write else 'pre_read'):
            raise TimeoutError('simulated timeout')
        if after_write and self.fault == 'invalid_readback':
            return float('nan')
        return self.values[address]

    def write(self, address, value):
        self.events.append(('write', address))
        if self.fault == 'send_before_apply':
            raise TimeoutError('simulated send failure')
        if self.fault != 'mismatch':
            self.values[address] = value
        if self.fault == 'send_after_apply':
            raise TimeoutError('simulated lost acknowledgement')


class Simulation:
    """Explicit fake approval only; does not alter runtime APPROVED_WRITES."""
    def __init__(self, controller, *, approved=(), limits=None):
        if type(controller) is not FakeController:
            raise TypeError('Only the in-memory fake controller is supported')
        self.controller = controller
        self.approved = frozenset(approved)
        self.limits = dict(limits or {})
        self.reconciliation_required = set()

    def execute(self, kind, number, value):
        old = requested = None
        try:
            requested = validate_candidate(kind, number, value)
            address = (kind, number)
            if address not in self.approved or self.reconciliation_required:
                raise PermissionError('Not approved for simulation or reconciliation required')
            requested = validate_installation_candidate(kind, number, requested, self.limits.get(address))
            old = validate_candidate(kind, number, self.controller.read(address))
        except Exception as exc:
            return Result(Outcome.REJECTED, old, requested, reason=type(exc).__name__)
        if old == requested:
            return Result(Outcome.UNCHANGED, old, requested, old)
        try:
            self.controller.write(address, requested)
            observed = validate_candidate(kind, number, self.controller.read(address, after_write=True))
        except Exception as exc:
            self.reconciliation_required.add(address)
            return Result(Outcome.UNCERTAIN, old, requested, reason=type(exc).__name__)
        if observed != requested:
            self.reconciliation_required.add(address)
            return Result(Outcome.MISMATCH, old, requested, observed)
        return Result(Outcome.CONFIRMED, old, requested, observed)

    def reconcile(self, kind, number):
        """Explicit read-only reconciliation; never retries or rolls back a write."""
        address = (kind, number)
        if address not in self.reconciliation_required:
            raise ValueError('No outstanding reconciliation')
        observed = validate_candidate(kind, number, self.controller.read(address))
        self.reconciliation_required.remove(address)
        return observed
