"""Offline candidate validation; no transport, no approved native writes."""
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from types import MappingProxyType


@dataclass(frozen=True)
class Candidate:
    minimum: Decimal
    maximum: Decimal
    step: Decimal


# Additional customer temperature trials; conservative increments pending physical checks.
MIXER_TRIAL = (200, 202, 203, 223, 225, 226, 250, 251)
PREPARED_CUSTOMER = (221, 244)
ADDITIONAL_TRIAL = (13, 49, 50, 51, 85, 249)
# Prepared addresses are catalogue-backed previews, not live authorization.
# Mode transitions restricted to normal heating modes, not off/cooling/holiday/party.
MIXER_DEPENDENCY = MappingProxyType({200:199,202:199,203:199,223:222,225:222,226:222,250:199,251:222})
CANDIDATES = MappingProxyType({
    ('SP', 69): Candidate(Decimal('10'), Decimal('25'), Decimal('0.5')),
    ('SP', 71): Candidate(Decimal('1'), Decimal('10'), Decimal('1')),
    ('SP', 72): Candidate(Decimal('-10'), Decimal('-1'), Decimal('1')),
    # Conservative whole-degree trial increments, not claims about physical UI resolution.
    ('SP', 76): Candidate(Decimal('0'), Decimal('45'), Decimal('1')),
    ('SP', 80): Candidate(Decimal('15'), Decimal('40'), Decimal('1')),
    ('SP', 81): Candidate(Decimal('20'), Decimal('50'), Decimal('1')),
    ('SP', 82): Candidate(Decimal('25'), Decimal('60'), Decimal('1')),
    ('SP', 83): Candidate(Decimal('10'), Decimal('75'), Decimal('1')),
    **{('SP', n): Candidate(Decimal('10'), Decimal('25'), Decimal('0.5')) for n in (200,223)},
    **{('SP', n): Candidate(Decimal('1'), Decimal('10'), Decimal('1')) for n in (202,225)},
    **{('SP', n): Candidate(Decimal('-10'), Decimal('-1'), Decimal('1')) for n in (203,226)},
    **{('SP', n): Candidate(Decimal('0'), Decimal('7'), Decimal('1')) for n in (13,221,244)},
    ('SP', 49): Candidate(Decimal('0'), Decimal('900'), Decimal('1')),
    ('SP', 50): Candidate(Decimal('0'), Decimal('600'), Decimal('1')),
    ('SP', 51): Candidate(Decimal('0'), Decimal('1'), Decimal('1')),
    ('SP', 85): Candidate(Decimal('5'), Decimal('45'), Decimal('1')),
    **{('SP', n): Candidate(Decimal('20'), Decimal('40'), Decimal('1')) for n in (249,250,251)},
})
APPROVED_WRITES = frozenset()
EXTENDED_TRIAL = (76, 80, 81, 82, 83, *MIXER_TRIAL, *ADDITIONAL_TRIAL)
LIVE_TRIAL_NUMBERS = (69,71,72,*EXTENDED_TRIAL)
CURVE_NUMBERS = (80, 81, 82)
DEPENDENCY_RANGES = MappingProxyType({79: (10, 60), 85: (5, 45), 347: (45, 75), 199: (0, 2), 222: (0, 2)})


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


def validate_trial_limits(number, limits):
    """New customer controls remain one-degree, explicitly bounded trials."""
    if number in EXTENDED_TRIAL:
        if type(limits) is not tuple or len(limits) != 2:
            raise ValueError('Explicit trial bounds required')
        lower = validate_candidate('SP', number, limits[0])
        upper = validate_candidate('SP', number, limits[1])
        if number == 13:
            if (lower, upper) != (Decimal('1'), Decimal('4')):
                raise ValueError('Mode trial restricted to confirmed automatic/continuous pair 1/4')
        elif upper - lower != CANDIDATES['SP', number].step:
            raise ValueError('Extended trial requires two adjacent allowed values')


def validate_dependency(number, value):
    """Numeric validation for separately allowlisted read-only dependency points."""
    if type(number) is not int or number not in DEPENDENCY_RANGES:
        raise ValueError('Unknown read-only dependency')
    v = _finite_decimal(value)
    low, high = DEPENDENCY_RANGES[number]
    if not low <= v <= high or v != v.to_integral_value():
        raise ValueError('Invalid read-only dependency')
    return v


def validate_trial_transition(number, old, target, limits, dependencies):
    """Additional conservative trial guards; not universal installation limits."""
    if number not in EXTENDED_TRIAL:
        raise ValueError('Unknown extended trial')
    validate_trial_limits(number, limits)
    old = validate_installation_candidate('SP', number, old, limits)
    target = validate_installation_candidate('SP', number, target, limits)
    if number != 13 and abs(target - old) > 1:
        raise ValueError('Trial change exceeds one degree')
    if number in CURVE_NUMBERS:
        required = (set(CURVE_NUMBERS) - {number}) | {79}
        if set(dependencies) != required:
            raise ValueError('Missing heating curve dependencies')
        maximum = validate_dependency(79, dependencies[79])
        others = {n: validate_candidate('SP', n, dependencies[n])
                  for n in CURVE_NUMBERS if n != number}
        for v in (old, target):
            points = {**others, number: v}
            a, b, c = (points[n] for n in CURVE_NUMBERS)
            if not a <= b <= c <= maximum:
                raise ValueError('Heating curve order or return limit violated')
    elif number == 83:
        if set(dependencies) != {85, 347}:
            raise ValueError('Missing DHW dependencies')
        minimum = validate_dependency(85, dependencies[85])
        maximum = validate_dependency(347, dependencies[347])
        for v in (old, target):
            precheck_dhw_normal_bounds(v, maximum, limits)
            if v < minimum:
                raise ValueError('DHW normal target below minimum target')
    elif number == 85:
        if set(dependencies) != {83, 347}:
            raise ValueError('Missing DHW dependencies')
        normal = validate_candidate('SP', 83, dependencies[83])
        maximum = validate_dependency(347, dependencies[347])
        if not max(old, target) <= normal <= maximum:
            raise ValueError('DHW minimum, normal or maximum out of order')
    elif number in MIXER_TRIAL:
        dependency = MIXER_DEPENDENCY[number]
        if set(dependencies) != {dependency} or validate_dependency(dependency, dependencies[dependency]) != 2:
            raise ValueError('Mixing circuit not confirmed active (type 2)')
    elif number in ADDITIONAL_TRIAL:
        if dependencies:
            raise ValueError('Unexpected trial dependencies')
        if number == 13 and {old,target} - {Decimal('1'),Decimal('4')}:
            raise ValueError('Mode outside verified trial pair')
    elif dependencies:
        raise ValueError('Unexpected trial dependencies')
