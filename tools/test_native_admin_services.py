"""Exercise actual service handlers with HA registry/auth/schema stubs and real SQLite.
No physical controller connection or HA installation is used.
"""
import asyncio
import sqlite3
import json
from contextlib import closing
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
from _heliotherm_polling_test.services import async_setup_services, PROVISION, STATUS, REVIEW, SUPERVISED, SNAPSHOT, HEALTH, SCHEDULE, CIRCULATION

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
        if data is None:data={'config_entry_id':'entry', **({'confirmation':True} if service not in (STATUS,SNAPSHOT,HEALTH, SCHEDULE) else {})}
        data=opts['schema'](data)
        return await handler(types.SimpleNamespace(data=data,context=types.SimpleNamespace(user_id=user),return_response=response))

    async def test_schedule_scope(self):
        from unittest.mock import AsyncMock
        with patch('_heliotherm_polling_test.services.native_schedules.snapshot', new_callable=AsyncMock) as read:
            read.return_value = {'programs': []}
            self.assertEqual(await self.call(SCHEDULE), {'programs': []})
            read.assert_awaited_once_with(self.hub, None)
            for value in (True, -1, 16, '0', None, 1.5):
                with self.assertRaises(Invalid):
                    await self.call(SCHEDULE, data={'config_entry_id':'entry', 'program':value})
            self.assertFalse(self.path.exists())

    def test_registered_actions_and_response_modes(self):
        self.assertEqual(set(self.handlers),{PROVISION,STATUS,REVIEW,SUPERVISED,SNAPSHOT,HEALTH, SCHEDULE, CIRCULATION, 'native_weekly_change'})
        self.assertEqual(self.handlers[PROVISION][1]['supports_response'],'optional')
        for action in (STATUS,REVIEW,SUPERVISED,SNAPSHOT,HEALTH, SCHEDULE):self.assertEqual(self.handlers[action][1]['supports_response'],'only')

    async def test_weekly_scope(self):
        action='native_weekly_change'
        data=dict(config_entry_id='entry',day=1,program=0,move='last',confirmation=True,edit_token='a'*32)
        for actor in (None,'member','inactive','unknown'):
            with self.assertRaises(ValidationError):
                await self.call(action,user=actor,data=data)
        for change in (dict(program=False),dict(program=1),dict(program=5),dict(day=True),
                       dict(move='6:15'),dict(confirmation=1),dict(state=1)):
            with self.assertRaises(Invalid):
                await self.call(action,data={**data,**change})

    async def test_circulation_scope(self):
        data=dict(config_entry_id='entry',day=1,edge='end',delta=-15,confirmation=True,edit_token='a'*32)
        for actor in (None,'member','inactive','unknown'):
            with self.assertRaises(ValidationError):
                await self.call(CIRCULATION,user=actor,data=data)
        for change in (dict(day=True),dict(confirmation=1),dict(delta=30),dict(program=2),
                       dict(day=7),dict(edge='state'),dict(edit_token='bad')):
            with self.assertRaises(Invalid):
                await self.call(CIRCULATION,data={**data,**change})
        self.hub._closed=False
        self.hub.available=True
        self.hub._active_task=None
        self.hub.diagnostics={'poll_status':'success'}
        self.assertEqual(await self.call(CIRCULATION,data=data),{'outcome':'stale'})

    async def test_admin_only_every_action(self):
        for actor in (None,'member','inactive','unknown'):
            for action in (PROVISION,STATUS,REVIEW,SNAPSHOT,HEALTH, SCHEDULE):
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

    async def test_snapshot_cached_review_only(self):
        from datetime import datetime, timezone
        from test_native_hub import HubTests
        hub,_=HubTests().make_hub()
        self.hub.parameter_index=hub.parameter_index
        self.hub.available=True
        self.hub.diagnostics={'poll_status':'success','poll_last_success':datetime.now(timezone.utc)}
        self.hub.data={'sp_069':20.0,'sp_071':3.0,'sp_072':-3.0,'sp_347':55,'sp_003':123}
        result=await self.call(SNAPSHOT)
        self.assertEqual(result['source'],'cached_poll')
        self.assertEqual(result['parameters']['SP69']['value'],20.0)
        self.assertEqual(result['parameters']['SP347']['value'],55)
        self.assertIsNone(result['parameters']['SP83']['value'])
        self.assertNotIn('SP3',result['parameters'])
        self.hub.diagnostics['poll_status']='partial'
        result=await self.call(SNAPSHOT)
        self.assertTrue(all(p['value'] is None for p in result['parameters'].values()))
        self.assertFalse(self.path.exists())

    async def test_operational_review_no_controller_io(self):
        from datetime import datetime, timezone
        from test_native_hub import HubTests
        hub,hp=HubTests().make_hub()
        self.runtime._engine=hub._engine
        self.hub.diagnostics={'poll_status':'success','poll_last_success':datetime.now(timezone.utc)}
        result=await self.call(HEALTH)
        self.assertEqual(result['polling']['poll_status'],'success')
        self.assertEqual(result['journal']['journal_health'],'missing')
        self.assertEqual(result['customer_requests']['arbitration']['requests'],0)
        self.assertFalse(hp.requests)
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

    async def test_supervised_denies_nonadmin_and_bad_schema(self):
        data={'config_entry_id':'entry','confirmation':True,'direction':'increase'}
        for user in (None,'member','inactive','unknown'):
            with self.assertRaises(ValidationError):
                await self.call(SUPERVISED,user=user,data=data)
        for extra in ({'direction':'other'},{'confirmation':False},{'number':71},{'user_id':'admin'}):
            with self.assertRaises(Invalid):
                await self.call(SUPERVISED,data={**data,**extra})
        self.assertFalse(self.path.exists())

    async def test_supervised_default_deny(self):
        data={'config_entry_id':'entry','confirmation':True,'direction':'increase'}
        with self.assertRaises(ValidationError):
            await self.call(SUPERVISED,data=data)
        self.assertFalse(self.path.exists())

    async def test_supervised_real_runtime_fixture(self):
        from test_native_runtime import CODEC, Stream, frame, session_ack
        from test_native_firmware import firmware_frame
        from test_native_hub import HubTests
        from _heliotherm_polling_test.native_write_transport import BoundedNativeSession, BoundedNativeExchange
        await self.call(PROVISION)
        hub,_=HubTests().make_hub()
        self.runtime._engine=hub._engine
        self.runtime._supervised_endpoint=('entry','offline',502)
        data={'config_entry_id':'entry','confirmation':True,'direction':'increase'}
        wire=Stream([session_ack(),firmware_frame(),frame(),frame('20.5'),frame('20.5'),firmware_frame(),session_ack()])
        with patch('_heliotherm_polling_test.native_write_runtime.NativeFrameCodec.from_installed',return_value=CODEC), patch('_heliotherm_polling_test.native_write_runtime.open_bounded_session',side_effect=lambda host,port,codec,deadline:BoundedNativeSession(BoundedNativeExchange(wire,codec),deadline)) as factory:
            with self.assertRaises(ValidationError):
                await self.call(SUPERVISED,data=data)
            self.entry.data.update(native_control_preview=True,native_stage_69=True,native_min_69='18',native_max_69='22')
            with self.assertRaises(ValidationError):
                await self.call(SUPERVISED,data=data)
            factory.assert_not_called()
            self.entry.data.update(native_min_69='20',native_max_69='20.5')
            result=await self.call(SUPERVISED,data=data)
            factory.assert_called_once()
        self.assertEqual(result['outcome'],'confirmed')
        self.assertEqual(wire.sent.count(b'SP,NR=69,VAL=20.5'),1)
        with closing(sqlite3.connect(self.path)) as db:
            reason=db.execute("SELECT reason FROM audit WHERE event='reserved'").fetchone()[0]
        self.assertEqual(json.loads(reason),{'actor':'admin'})
        with self.assertRaises(PermissionError):
            await self.runtime.async_request_change(69,20)

    async def test_customer_runtime_opt_in_and_actor(self):
        from test_native_runtime import CODEC, Stream, frame, session_ack
        from test_native_firmware import firmware_frame
        from test_native_hub import HubTests
        from _heliotherm_polling_test.native_write_transport import BoundedNativeSession, BoundedNativeExchange
        await self.call(PROVISION)
        hub,_=HubTests().make_hub()
        self.runtime._engine=hub._engine
        self.runtime._supervised_endpoint=('entry','offline',502)
        admin=types.SimpleNamespace(user_id='admin')
        self.entry.data.update(native_control_preview=True,native_stage_69=True,native_min_69='20',native_max_69='20.5')
        wire=Stream([session_ack(),firmware_frame(),frame(),frame('20.5'),frame('20.5'),firmware_frame(),session_ack()])
        with patch('_heliotherm_polling_test.native_write_runtime.NativeFrameCodec.from_installed',return_value=CODEC), patch('_heliotherm_polling_test.native_write_runtime.open_bounded_session',side_effect=lambda host,port,codec,deadline:BoundedNativeSession(BoundedNativeExchange(wire,codec),deadline)) as factory:
            with self.assertRaises(PermissionError):
                await self.runtime.async_request_change(69,20.5,context=admin)
            self.entry.data['native_enable_customer_sp69']=True
            for actor in (None,'member','inactive','unknown'):
                with self.assertRaises(PermissionError):
                    await self.runtime.async_request_change(69,20.5,context=types.SimpleNamespace(user_id=actor))
            with self.assertRaises(PermissionError):
                await self.runtime.async_request_change(71,3,context=admin)
            with self.assertRaises(ValueError):
                await self.runtime.async_request_change(69,21,context=admin)
            factory.assert_not_called()
            result=await self.runtime.async_request_change(69,20.5,context=admin)
            factory.assert_called_once()
        self.assertEqual(result.outcome,Outcome.CONFIRMED)
        self.assertEqual(wire.sent.count(b'SP,NR=69,VAL=20.5'),1)
        self.assertEqual(wire.sent.count(b'SP,NR=9'),2)
        with closing(sqlite3.connect(self.path)) as db:
            reason=db.execute("SELECT reason FROM audit WHERE event='reserved'").fetchone()[0]
        self.assertEqual(json.loads(reason),{'actor':'admin'})

    async def test_customer_offsets_individual_opt_in_and_round_trip(self):
        from test_native_runtime import CODEC, Stream, frame, session_ack
        from test_native_firmware import firmware_frame
        from test_native_hub import HubTests
        from _heliotherm_polling_test.native_write_transport import BoundedNativeSession, BoundedNativeExchange
        await self.call(PROVISION)
        hub,_=HubTests().make_hub()
        self.runtime._engine=hub._engine
        self.runtime._supervised_endpoint=('entry','offline',502)
        admin=types.SimpleNamespace(user_id='admin')
        self.entry.data.update(native_control_preview=True)
        for n,lo,hi in ((71,'3','4'),(72,'-4','-3')):
            self.entry.data.update({f'native_stage_{n}':True,f'native_min_{n}':lo,f'native_max_{n}':hi})
        for n,old,new in ((71,3,4),(72,-3,-4)):
            key=f'native_enable_customer_sp{n}'
            with patch('_heliotherm_polling_test.native_write_runtime.open_bounded_session') as factory:
                with self.assertRaises(PermissionError):
                    await self.runtime.async_request_change(n,new,context=admin)
                factory.assert_not_called()
            self.entry.data[key]=True
            for before,after in ((old,new),(new,old)):
                wire=Stream([session_ack(),firmware_frame(),frame(str(before),number=n),
                    frame(str(after),number=n),frame(str(after),number=n),firmware_frame(),session_ack()])
                with patch('_heliotherm_polling_test.native_write_runtime.NativeFrameCodec.from_installed',return_value=CODEC), patch('_heliotherm_polling_test.native_write_runtime.open_bounded_session',side_effect=lambda host,port,codec,deadline:BoundedNativeSession(BoundedNativeExchange(wire,codec),deadline)) as factory:
                    with self.assertRaises(ValueError):
                        await self.runtime.async_request_change(n,after+0.5,context=admin)
                    factory.assert_not_called()
                    result=await self.runtime.async_request_change(n,after,context=admin)
                self.assertEqual(result.outcome,Outcome.CONFIRMED)
                self.assertEqual(wire.sent.count(f'SP,NR={n},VAL={after}'.encode()),1)
        self.assertEqual(self.journal.snapshot()['confirmed'],4)
        self.assertFalse(self.journal.snapshot()['reconciliation_required'])
        for n in (3,80,83,347,415):
            with self.assertRaises(PermissionError):
                await self.runtime.async_request_change(n,20,context=admin)

if __name__=='__main__':unittest.main(verbosity=2)
