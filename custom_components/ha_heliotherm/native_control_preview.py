"""Staged customer configuration. Never grants native write permission."""
from decimal import Decimal, InvalidOperation
from .native_write_policy import CANDIDATES, validate_installation_candidate, validate_candidate, authorize_write, EXTENDED_TRIAL, validate_trial_limits

PREVIEW = 'native_control_preview'
CUSTOMER_SP69 = 'native_enable_customer_sp69'
NUMBERS = (69, 71, 72, *EXTENDED_TRIAL)
CUSTOMER_KEYS = {n: f'native_enable_customer_sp{n}' for n in NUMBERS}


def defaults():
    fields = {PREVIEW: False, **{key: False for key in CUSTOMER_KEYS.values()}}
    for n in NUMBERS:
        fields.update({f'native_stage_{n}': False, f'native_min_{n}': '', f'native_max_{n}': ''})
    return fields


def staged_configuration(data):
    """Validate persisted or proposed fields; no implicit bounds or approvals."""
    fields = defaults()
    fields.update({key: data[key] for key in fields if key in data})
    if type(fields[PREVIEW]) is not bool:
        raise ValueError('Invalid preview setting')
    selected = {}
    for n in NUMBERS:
        enabled, low, high = (fields[f'native_{key}_{n}'] for key in ('stage','min','max'))
        if type(enabled) is not bool:
            raise ValueError('Invalid staged selection')
        if not all(type(v) is str and len(v) <= 24 for v in (low, high)):
            raise ValueError('Invalid installation limits')
        if not enabled and low == high == '':
            continue
        try:
            limits = (Decimal(low), Decimal(high))
            validate_installation_candidate('SP', n, limits[0], limits)
            if enabled:
                validate_trial_limits(n, limits)
        except (InvalidOperation, ValueError, OverflowError) as exc:
            raise ValueError('Invalid installation limits') from exc
        if enabled:
            selected[n] = limits
    for n, key in CUSTOMER_KEYS.items():
        if type(fields[key]) is not bool:
            raise ValueError('Invalid customer control setting')
        if fields[key] and (not fields[PREVIEW] or n not in selected):
            raise ValueError(f'Customer SP{n} requires explicit staging')
    return fields[PREVIEW], selected

def customer_limits(data, number):
    preview, selected = staged_configuration(data)
    if number in CUSTOMER_KEYS and preview and data.get(CUSTOMER_KEYS[number], False) is True:
        return selected.get(number)
    return None


def customer_sp69_limits(data):
    return customer_limits(data, 69)


def preview_bounds(number, selected):
    rule = CANDIDATES['SP', number]
    low, high = selected.get(number, (rule.minimum, rule.maximum))
    return float(low), float(high), float(rule.step)


def observed_value(number, value):
    """Only expose finite valid observed candidate values, never optimistic state."""
    try:
        return float(validate_candidate('SP', number, value))
    except ValueError:
        return None


def deny_change(number, value):
    authorize_write('SP', number, value)
