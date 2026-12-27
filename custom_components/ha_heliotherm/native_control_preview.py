"""Staged customer configuration. Never grants native write permission."""
from decimal import Decimal, InvalidOperation
from .native_write_policy import CANDIDATES, validate_installation_candidate, validate_candidate, authorize_write, EXTENDED_TRIAL, validate_trial_limits, PREPARED_CUSTOMER, LIVE_TRIAL_NUMBERS

PREVIEW = 'native_control_preview'
CUSTOMER_SP69 = 'native_enable_customer_sp69'
NUMBERS = (*LIVE_TRIAL_NUMBERS, *PREPARED_CUSTOMER)
CUSTOMER_KEYS = {n: f'native_enable_customer_sp{n}' for n in LIVE_TRIAL_NUMBERS}
LOCAL_VERIFICATION = {n: f'native_verify_customer_sp{n}' for n in (200,202,203,223,225,226,13,49,50,51,85,249,250,251)}


def control_sections():
    """Keep the controller menu order and put write permission last."""
    for n in (13, 69, 71, 72, 76, 80, 81, 82, 83, 85, 49, 50, 51,
              221, 200, 202, 203, 244, 223, 225, 226, 249, 250, 251):
        keys = [f'native_stage_{n}', f'native_min_{n}', f'native_max_{n}']
        for mapping in (LOCAL_VERIFICATION, CUSTOMER_KEYS):
            if n in mapping:
                keys.append(mapping[n])
        yield f'sp_{n}', keys


def defaults():
    fields = {PREVIEW: False, **{key: False for key in CUSTOMER_KEYS.values()},
              **{key: False for key in LOCAL_VERIFICATION.values()}}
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
    for key in LOCAL_VERIFICATION.values():
        if type(fields[key]) is not bool:
            raise ValueError('Invalid local verification setting')
    for n, key in CUSTOMER_KEYS.items():
        if type(fields[key]) is not bool:
            raise ValueError('Invalid customer control setting')
        if fields[key] and n in LOCAL_VERIFICATION and fields[LOCAL_VERIFICATION[n]] is not True:
            raise ValueError(f'Customer SP{n} requires verified local customer menu mapping and applicability')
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
