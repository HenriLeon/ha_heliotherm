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
    ('SP', 69): Candidate(Decimal('10'), Decimal('25'), Decimal('0.5')),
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


def _finite_decimal(value):
    if type(value) not in (int, float, Decimal):
        raise ValueError('Numeric value required')
    result = Decimal(str(value))
    if not result.is_finite():
        raise ValueError('Finite value required')
    return result


def validate_installation_candidate(kind, number, value, limits):
    """Offline check of a candidate against explicitly supplied narrower bounds.

    Limits are (minimum, maximum) in native engineering units, not approval.
    Missing limits deny validation. No default installation limits are assumed.
    """
    requested = validate_candidate(kind, number, value)
    if type(limits) is not tuple or len(limits) != 2:
        raise ValueError('Explicit installation bounds required')
    lower = validate_candidate(kind, number, limits[0])
    upper = validate_candidate(kind, number, limits[1])
    if lower > upper or not lower <= requested <= upper:
        raise ValueError('Outside installation bounds or invalid bounds')
    return requested


def precheck_dhw_normal_bounds(value, ww_max, limits):
    """Experimental SP83/SP347 dependency check, NOT candidate validation.

    Caller supplies an observed WW Max; freshness/identity and increment are
    not established here. SP83 remains outside CANDIDATES and all writes denied.
    """
    requested = _finite_decimal(value)
    maximum = _finite_decimal(ww_max)
    if not Decimal('45') <= maximum <= Decimal('75'):
        raise ValueError('Invalid WW Max dependency')
    if type(limits) is not tuple or len(limits) != 2:
        raise ValueError('Explicit installation bounds required')
    lower, upper = map(_finite_decimal, limits)
    if not Decimal('10') <= lower <= upper <= Decimal('75'):
        raise ValueError('Invalid installation bounds')
    if not lower <= requested <= min(upper, maximum):
        raise ValueError('Outside effective DHW bounds')
    return requested
