"""Offline candidate validation; no transport, no approved native writes."""
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from types import MappingProxyType


@dataclass(frozen=True)
class Candidate:
    minimum: Decimal
    maximum: Decimal
    step: Decimal


CANDIDATES = MappingProxyType({
    ('SP', 69): Candidate(Decimal('10'), Decimal('25'), Decimal('0.1')),
    ('SP', 71): Candidate(Decimal('1'), Decimal('10'), Decimal('1')),
    ('SP', 72): Candidate(Decimal('-10'), Decimal('-1'), Decimal('1')),
})
APPROVED_WRITES = frozenset()


def validate_candidate(kind, number, value):
    """Check documented bounds and physical increment, NOT authorization."""
    if type(kind) is not str or type(number) is not int:
        raise ValueError('Invalid address')
    rule = CANDIDATES.get((kind, number))
    if rule is None:
        raise ValueError('Unknown or unverified candidate')
    if type(value) not in (int, float, Decimal):
        raise ValueError('Numeric value required')
    try:
        number_value = Decimal(str(value))
        if not number_value.is_finite() or not rule.minimum <= number_value <= rule.maximum:
            raise ValueError('Outside documented bounds')
        # Avoid context rounding: compare exact integer ratios.
        numerator, denominator = number_value.as_integer_ratio()
        step_n, step_d = rule.step.as_integer_ratio()
        if (numerator * step_d) % (denominator * step_n):
            raise ValueError('Invalid adjustment increment')
    except (InvalidOperation, OverflowError) as exc:
        raise ValueError('Invalid numeric value') from exc
    return number_value


def authorize_write(kind, number, value):
    """Fail closed throughout this development stage, even for valid candidates."""
    raise PermissionError('Native writes are not enabled in this development stage')
