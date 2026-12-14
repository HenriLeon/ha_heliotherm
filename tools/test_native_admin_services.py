"""Exercise actual service handlers with HA registry/auth/schema stubs and real SQLite.
No physical controller connection or HA installation is used.
"""
import asyncio
from pathlib import Path
import tempfile
import types
import unittest
from decimal import Decimal
from unittest.mock import patch
from test_native_hub import stub, FakeHass
from _heliotherm_polling_test.native_write_runtime import NativeWriteRuntime
from _heliotherm_polling_test.native_write_journal import RuntimeJournal, endpoint_binding, Result, Outcome

class Invalid(ValueError): pass
class HAError(Exception): pass
class ValidationError(HAError): pass
stub('voluptuous', Schema=lambda validator: validator, Invalid=Invalid)
stub('homeassistant.config_entries', ConfigEntryState=types.SimpleNamespace(LOADED='loaded'))
stub('homeassistant.core', SupportsResponse=types.SimpleNamespace(OPTIONAL='optional', ONLY='only'), callback=lambda f:f)
stub('homeassistant.exceptions', HomeAssistantError=HAError, ServiceValidationError=ValidationError)
stub('_heliotherm_polling_test.const', DOMAIN='ha_heliotherm', CONF_PROTOCOL='protocol', PROTOCOL_NATIVE='native_tcp')
from _heliotherm_polling_test.services import async_setup_services, PROVISION, STATUS, REVIEW

class ServicesTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/'journal.sqlite3'
        self.journal=RuntimeJournal(self.path,endpoint_binding('entry','offline',502))
        self.hass=FakeHass(); self.runtime=NativeWriteRuntime(self.hass,self.journal)
        self.addAsyncCleanup(self.runtime.async_shutdown)
        self.entry=types.SimpleNamespace(entry_id='entry',domain='ha_heliotherm',state='loaded',disabled_by=None,data={'name':'test','host':'offline','port':502,'protocol':'native_tcp'})
        self.hass.config_entries=types.SimpleNamespace(async_get_entry=lambda entry_id:self.entry if entry_id=='entry' else None)
        self.hub=types.SimpleNamespace(is_native=True,write_runtime=self.runtime)
        self.hass.data={'ha_heliotherm':{'test':{'hub':self.hub}}}
        async def lookup(actor):
            if actor=='unknown':return None
            return types.SimpleNamespace(id=actor,is_active=actor!='inactive',is_admin=actor in ('admin','inactive'))
        self.hass.auth=types.SimpleNamespace(async_get_user=lookup)
        self.handlers={}
        def register(domain,service,handler,**kwargs):
            self.assertEqual(domain,'ha_heliotherm');self.handlers[service]=(handler,kwargs)
        self.hass.services=types.SimpleNamespace(async_register=register)
        async_setup_services(self.hass)

    async def call(self, service, *, user='admin', data=None, response=True):
        handler,opts=self.handlers[service]
        if data is None:data={'config_entry_id':'entry', **({'confirmation':True} if service!=STATUS else {})}
        data=opts['schema'](data)
        return await handler(types.SimpleNamespace(data=data,context=types.SimpleNamespace(user_id=user),return_response=response))

    def test_registered_actions_and_response_modes(self):
        self.assertEqual(set(self.handlers),{PROVISION,STATUS,REVIEW})
        self.assertEqual(self.handlers[PROVISION][1]['supports_response'],'optional')
        for action in (STATUS,REVIEW):self.assertEqual(self.handlers[action][1]['supports_response'],'only')

    async def test_admin_only_every_action(self):
        for actor in (None,'member','inactive','unknown'):
            for action in (PROVISION,STATUS,REVIEW):
                with self.subTest(actor=actor,action=action),self.assertRaises(ValidationError):await self.call(action,user=actor)
        self.assertFalse(self.path.exists())

    async def test_reject_spoofed_identity_and_nonboolean_confirmation(self):
        for data in ({'config_entry_id':'entry','confirmation':1},{'config_entry_id':'entry','confirmation':False}, {'config_entry_id':'entry','confirmation':True,'user_id':'admin'},{'config_entry_id':'../entry','confirmation':True},{'config_entry_id':'entry'}):
            with self.subTest(data=data),self.assertRaises(Invalid):await self.call(PROVISION,data=data)
        self.assertFalse(self.path.exists())

    async def test_wrong_entry_never_provisions(self):
        with self.assertRaises(ValidationError):await self.call(PROVISION,data={'config_entry_id':'other','confirmation':True})
        for field,value in [('domain','other'),('state','not_loaded'),('disabled_by','user')]:
            before=getattr(self.entry,field);setattr(self.entry,field,value)
            with self.assertRaises(ValidationError):await self.call(PROVISION)
            setattr(self.entry,field,before)
        self.assertFalse(self.path.exists())

    async def test_modbus_and_stale_endpoint_denied(self):
        for key,val in [('protocol','modbus'),('host','other'),('port',503),('port',True)]:
            before=self.entry.data[key];self.entry.data[key]=val
            with self.assertRaises(ValidationError):await self.call(PROVISION)
            self.entry.data[key]=before
        self.hub.is_native=False
        with self.assertRaises(ValidationError):await self.call(PROVISION)
        self.assertFalse(self.path.exists())

    async def test_status_is_read_only(self):
        self.assertEqual((await self.call(STATUS))['journal_health'],'missing')
        self.assertFalse(self.path.exists());self.assertEqual(list(self.path.parent.iterdir()),[])

    async def test_provision_persists_without_authorizing(self):
        result=await self.call(PROVISION)
        self.assertEqual(result['journal_health'],'available');self.assertEqual(result['reserved'],0)
        self.assertFalse(result['reconciliation_required']);self.assertEqual(result['transaction_state'],'clear')
        self.assertIsNone(self.runtime._session_factory)
        with self.assertRaises(PermissionError):await self.runtime.async_request_change(69,20)
        with self.assertRaises(ValidationError):await self.call(PROVISION)
        self.assertEqual(await self.call(STATUS),result)

    async def test_optional_response(self):
        self.assertIsNone(await self.call(PROVISION,response=False))
        self.assertEqual((await self.call(STATUS))['journal_health'],'available')

    async def test_missing_after_provision_denies_recreation(self):
        await self.call(PROVISION);self.path.unlink()
        self.assertEqual((await self.call(STATUS))['journal_health'],'missing_after_provisioning')
        with self.assertRaises(ValidationError):await self.call(PROVISION)
        self.assertFalse(self.path.exists())

    async def test_review_is_read_only_and_no_live_reconciliation(self):
        await self.call(PROVISION)
        self.journal.execute_reserved(69,Decimal('20.5'),lambda:Result(Outcome.UNCERTAIN,Decimal('20'),Decimal('20.5')))
        before=self.path.read_bytes(); result=await self.call(REVIEW)
        self.assertEqual(result['parameter'],'SP 69');self.assertEqual(result['requested_value'],'20.5')
        self.assertFalse(result['live_reconciliation_available']);self.assertEqual(result['transaction_state'],'uncertain')
        self.assertEqual(self.path.read_bytes(),before)
        self.assertNotIn('token',await self.call(STATUS))
        self.assertTrue((await self.call(STATUS))['reconciliation_required'])
        with self.assertRaises(PermissionError):await self.runtime.async_reconcile(types.SimpleNamespace(user_id='admin'),result['token'],20.5,confirmation=True)

    async def test_review_missing_or_clear_journal(self):
        with self.assertRaises(HAError):await self.call(REVIEW)
        await self.call(PROVISION)
        with self.assertRaises(ValidationError):await self.call(REVIEW)

    async def test_closed_runtime_denied(self):
        await self.runtime.async_shutdown()
        with self.assertRaises(ValidationError):await self.call(PROVISION)
        self.assertFalse(self.path.exists())

    async def test_provisioning_failure_not_retried(self):
        with patch.object(RuntimeJournal,'initialize',side_effect=OSError('fixture')):
            with self.assertRaises(HAError):await self.call(PROVISION)
        self.assertEqual((await self.call(STATUS))['journal_health'],'missing_after_provisioning')
        with self.assertRaises(ValidationError):await self.call(PROVISION)

if __name__=='__main__':unittest.main(verbosity=2)
