"""Administrator-only actions, including on-demand schedule reads."""
from . import native_schedules, native_circulation, native_weekly
import re
import sqlite3
import math

import voluptuous as vol
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import SupportsResponse, callback
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError

from .const import DOMAIN, CONF_PROTOCOL, PROTOCOL_NATIVE
from .native_terms import display
from .native_write_journal import JournalBlocked
from .native_write_runtime import NativeWriteRuntime, require_admin

PROVISION = 'provision_native_write_journal'
STATUS = 'native_write_journal_status'
REVIEW = 'review_native_reconciliation'
SUPERVISED = 'supervised_sp69_test'
SNAPSHOT = 'native_configuration_snapshot'
HEALTH = 'native_operational_review'
SCHEDULE = 'native_schedule_snapshot'
CIRCULATION = 'native_circulation_change'
WEEKLY = 'native_weekly_change'
# Explicit review scope: no credentials, raw frames, identifiers or arbitrary addresses.
REVIEW_NUMBERS = frozenset((69, 71, 72, 73, 74, 75, 76, 77, 78, 79, 80, 81, 82, 83, 84, 85, 86, 347))
# Explicit additional review addresses, not a claim of specialist access level.
SPECIALIST_REVIEW = frozenset((13,49,50,51,249,250,251,28,29,33,34,35,36,37,38,39,40,41,42,43,
    44,45,46,47,48,140,142,143,148,199,200,202,203,204,205,206,207,208,
    209,210,211,212,213,214,215,216,217,218,219,220,221,222,223,225,226,
    227,228,229,230,231,232,233,234,236,237,238,239,240,241,242,243,244,
    245,246,247,248,270))


def _validate(data, *, confirmation):
    expected = {'config_entry_id', 'confirmation'} if confirmation else {'config_entry_id'}
    if not isinstance(data, dict) or set(data) != expected:
        raise vol.Invalid('Supply exactly the documented fields')
    entry_id = data['config_entry_id']
    if type(entry_id) is not str or not re.fullmatch(r'[A-Za-z0-9_-]{1,80}', entry_id):
        raise vol.Invalid('Invalid configuration entry ID')
    if confirmation and data['confirmation'] is not True:
        raise vol.Invalid('Explicit confirmation must be true')
    return data


def _confirmed(data):
    return _validate(data, confirmation=True)


def _status(data):
    return _validate(data, confirmation=False)


def _supervised(data):
    if not isinstance(data, dict) or set(data) != {'config_entry_id','confirmation','direction'}:
        raise vol.Invalid('Supply exactly the documented fields')
    _confirmed({k:v for k,v in data.items() if k != 'direction'})
    if type(data['direction']) is not str or data['direction'] not in ('increase','restore'):
        raise vol.Invalid('Invalid test direction')
    return data


def _schedule(data):
    if not isinstance(data, dict):
        raise vol.Invalid('Expected action fields')
    _status({k:v for k,v in data.items() if k != 'program'})
    if 'program' in data and (type(data['program']) is not int or not 0 <= data['program'] < 16):
        raise vol.Invalid('Expected program index 0–15')
    return data


def _weekly(data):
    if not isinstance(data, dict) or set(data) != {
            'config_entry_id', 'edit_token', 'day', 'program', 'move', 'confirmation'}:
        raise vol.Invalid('Supply exactly the documented fields')
    _confirmed({k:data[k] for k in ('config_entry_id','confirmation')})
    if (type(data['day']) is not int or data['day'] not in range(7)
            or type(data['program']) is not int or data['program'] not in native_weekly.PROGRAMS
            or type(data['move']) is not str
            or not re.fullmatch('first|last|merge|[0-5]:-?15', data['move'])
            or type(data['edit_token']) is not str
            or not re.fullmatch('[a-f0-9]{32}', data['edit_token'])):
        raise vol.Invalid('Invalid weekly change')
    return data


def _circulation(data):
    if not isinstance(data, dict) or set(data) != {
            'config_entry_id', 'edit_token', 'day', 'edge', 'delta', 'confirmation'}:
        raise vol.Invalid('Supply exactly the documented fields')
    _confirmed({k:data[k] for k in ('config_entry_id','confirmation')})
    if (type(data['day']) is not int or data['day'] not in range(7)
            or type(data['delta']) is not int or data['delta'] not in (-15, 15)
            or data['edge'] not in ('start', 'end')
            or type(data['edit_token']) is not str
            or not re.fullmatch('[a-f0-9]{32}', data['edit_token'])):
        raise vol.Invalid('Invalid circulation change')
    return data


CONFIRMED_SCHEMA = vol.Schema(_confirmed)
SUPERVISED_SCHEMA = vol.Schema(_supervised)
STATUS_SCHEMA = vol.Schema(_status)


def _runtime(hass, entry_id):
    """Resolve only the current loaded native entry, not a caller-supplied path."""
    entry = hass.config_entries.async_get_entry(entry_id)
    if (entry is None or entry.entry_id != entry_id or entry.domain != DOMAIN
            or entry.state != ConfigEntryState.LOADED or entry.disabled_by is not None
            or entry.data.get(CONF_PROTOCOL) != PROTOCOL_NATIVE):
        raise ServiceValidationError('A loaded native Heliotherm configuration entry is required')
    hub = hass.data.get(DOMAIN, {}).get(entry.data.get('name'), {}).get('hub')
    runtime = getattr(hub, 'write_runtime', None)
    if (getattr(hub, 'is_native', False) is not True
            or not isinstance(runtime, NativeWriteRuntime)
            or not runtime.matches_configuration(entry_id, entry.data.get('host'), entry.data.get('port'))):
        raise ServiceValidationError('Native runtime is unavailable or configuration has changed')
    return runtime


@callback
def async_setup_services(hass):
    """Register once at integration setup, not for individual entries."""
    async def resolve(call, *, confirmation):
        # Never trust a user ID supplied in service data. Check HA context before
        # disclosing entry existence, then recheck in the administrative method.
        try:
            await require_admin(hass, call.context, confirmation)
        except PermissionError as exc:
            raise ServiceValidationError('Active administrator and explicit confirmation required') from exc
        return _runtime(hass, call.data['config_entry_id'])

    async def provision(call):
        runtime = await resolve(call, confirmation=call.data['confirmation'])
        try:
            result = await runtime.async_provision_journal(call.context, confirmation=True)
        except FileExistsError as exc:
            raise ServiceValidationError('Journal already exists or was previously provisioned; recreation is forbidden') from exc
        except PermissionError as exc:
            raise ServiceValidationError('Administrative operation not authorised') from exc
        except (OSError, sqlite3.Error, JournalBlocked, RuntimeError) as exc:
            raise HomeAssistantError('Journal provisioning failed or runtime is busy; inspect status before any further action') from exc
        if result['journal_health'] != 'available':
            raise HomeAssistantError('Journal was not verified after provisioning; do not retry or remove its files')
        if call.return_response:
            return result
        return None

    async def status(call):
        runtime = await resolve(call, confirmation=True)
        return await runtime.async_diagnostics()

    async def review(call):
        runtime = await resolve(call, confirmation=call.data['confirmation'])
        try:
            token, number, requested, state = await runtime.async_review_reconciliation(call.context, confirmation=True)
        except PermissionError as exc:
            raise ServiceValidationError('Administrative operation not authorised') from exc
        except JournalBlocked as exc:
            raise ServiceValidationError('No reviewable unresolved transaction or journal validation failed') from exc
        except (OSError, sqlite3.Error, RuntimeError) as exc:
            raise HomeAssistantError('Journal review unavailable; no reconciliation performed') from exc
        # The token is returned only to this authenticated caller. Never publish
        # it as an entity attribute. A review does not clear or modify the journal.
        return {'token': token, 'parameter': f'SP {number}', 'requested_value': str(requested),
                'transaction_state': state, 'live_reconciliation_available': False}

    async def snapshot(call):
        await resolve(call, confirmation=True)
        entry = hass.config_entries.async_get_entry(call.data['config_entry_id'])
        hub = hass.data[DOMAIN][entry.data['name']]['hub']
        # Cache only. No extra polling, socket, journal reservation or file writes.
        d = hub.diagnostics
        stamp = d.get('poll_last_success')
        good = hub.available and d.get('poll_status') == 'success'
        values = dict(hub.data) if good else {}
        rows = {}
        for p in hub.parameter_index.values():
            if p.kind != 'SP' or p.number not in (REVIEW_NUMBERS | SPECIALIST_REVIEW):
                continue
            v = values.get(p.key)
            valid = type(v) in (int, float) and math.isfinite(v)
            rows[f'SP{p.number}'] = {'label':display(p, hub), 'unit':p.unit,
                                    'value':v if valid else None,
                                    'status':'observed' if valid else 'not_observed',
                                    'review_group':'heating_dhw' if p.number in REVIEW_NUMBERS else 'additional_configuration'}
        return {'source':'cached_poll', 'poll_status':d.get('poll_status'),
                'last_success':stamp.isoformat() if stamp is not None else None,
                'parameters':rows}

    async def health(call):
        runtime = await resolve(call, confirmation=True)
        journal = await runtime.async_diagnostics()
        entry = hass.config_entries.async_get_entry(call.data['config_entry_id'])
        if _runtime(hass, call.data['config_entry_id']) is not runtime:
            raise ServiceValidationError('Runtime changed during review')
        hub = hass.data[DOMAIN][entry.data['name']]['hub']
        d = dict(hub.diagnostics)
        if getattr(hub, "background", None):
            d["background"] = hub.background.diagnostics()
        stamp = d.get('poll_last_success')
        if stamp is not None:
            d['poll_last_success'] = stamp.isoformat()
        return {'polling':d, 'journal':journal,
                'customer_requests':runtime.arbitration_diagnostics(),
                'counter_scope':'current runtime; resets on reload or restart'}

    async def supervised(call):
        runtime = await resolve(call, confirmation=call.data['confirmation'])
        entry = hass.config_entries.async_get_entry(call.data['config_entry_id'])
        try:
            result = await runtime.async_supervised_sp69(call.context, entry, call.data['direction'], confirmation=True)
        except (PermissionError, ValueError) as exc:
            raise ServiceValidationError('Supervised test not authorised or configuration invalid') from exc
        except (OSError, sqlite3.Error, RuntimeError) as exc:
            raise HomeAssistantError('Test failed or unavailable; inspect journal and physical setting; do not retry automatically') from exc
        return {'outcome': result.outcome.value,
                'previous': None if result.previous is None else str(result.previous),
                'requested': str(result.requested),
                'observed': None if result.observed is None else str(result.observed),
                'reason': result.reason}

    async def schedule(call):
        runtime = await resolve(call, confirmation=True)
        key = call.data['config_entry_id']
        entry = hass.config_entries.async_get_entry(key)
        hub = hass.data[DOMAIN][entry.data['name']]['hub']
        try:
            result = await native_schedules.snapshot(hub, call.data.get('program'))
        except Exception:
            raise HomeAssistantError('Schedule unavailable, busy or unsupported. No automatic retry.') from None
        if _runtime(hass, key) is not runtime:
            raise ServiceValidationError('Runtime changed during schedule read')
        native_circulation.offer(runtime, call.context.user_id, result)
        native_weekly.offer(runtime, hub, call.context.user_id, result)
        return result

    async def change(call, editor):
        runtime = await resolve(call, confirmation=call.data['confirmation'])
        entry = hass.config_entries.async_get_entry(call.data['config_entry_id'])
        hub = hass.data[DOMAIN][entry.data['name']]['hub']
        if (not call.return_response or hub._closed or not hub.available
                or hub.diagnostics.get('poll_status') != 'success'
                or getattr(hub, '_schedule_task', None) is not None
                or (hub._active_task is not None and not hub._active_task.done())):
            return {'outcome':'refused'}
        return await editor.apply_change(runtime, call.context.user_id, call.data)

    async def circulation(call):
        return await change(call, native_circulation)

    async def weekly(call):
        return await change(call, native_weekly)

    hass.services.async_register(DOMAIN, WEEKLY, weekly, schema=vol.Schema(_weekly),
                                 supports_response=SupportsResponse.ONLY)

    hass.services.async_register(DOMAIN, CIRCULATION, circulation, schema=vol.Schema(_circulation),
                                 supports_response=SupportsResponse.ONLY)
    hass.services.async_register(DOMAIN, SCHEDULE, schedule, schema=vol.Schema(_schedule),
                                 supports_response=SupportsResponse.ONLY)
    hass.services.async_register(DOMAIN, HEALTH, health, schema=STATUS_SCHEMA,
                                 supports_response=SupportsResponse.ONLY)
    hass.services.async_register(DOMAIN, SNAPSHOT, snapshot, schema=STATUS_SCHEMA,
                                 supports_response=SupportsResponse.ONLY)
    hass.services.async_register(DOMAIN, SUPERVISED, supervised, schema=SUPERVISED_SCHEMA,
                                 supports_response=SupportsResponse.ONLY)
    hass.services.async_register(DOMAIN, PROVISION, provision, schema=CONFIRMED_SCHEMA,
                                 supports_response=SupportsResponse.OPTIONAL)
    hass.services.async_register(DOMAIN, STATUS, status, schema=STATUS_SCHEMA,
                                 supports_response=SupportsResponse.ONLY)
    hass.services.async_register(DOMAIN, REVIEW, review, schema=CONFIRMED_SCHEMA,
                                 supports_response=SupportsResponse.ONLY)
