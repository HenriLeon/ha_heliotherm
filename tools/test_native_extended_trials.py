"""Synthetic customer extension tests. No network or physical controller."""
import asyncio
import threading
from pathlib import Path
import tempfile
import types
import unittest
from unittest.mock import patch
from decimal import Decimal
import test_native_hub as hub_tests
from test_native_runtime import CODEC, Stream, checksum, session_ack
from test_native_firmware import firmware_frame
from _heliotherm_polling_test.native_write_runtime import NativeWriteRuntime
from _heliotherm_polling_test.native_write_journal import RuntimeJournal, endpoint_binding, Outcome, JournalBlocked
from _heliotherm_polling_test.native_write_transport import (
    NORMAL, BoundedNativeSession, BoundedNativeExchange)

# Independent recorded catalogue metadata fixture. No live values.
META = {
    13: ('Betriebsart','1','0','0',0,7),
    49: ('WW Zirk.Pumpe Sperrzeit (Sec)','2','0','0',0,900),
    250: ('MKR1 Party RLT min.','1','0','0',20,40),
    251: ('MKR2 Party RLT min.','1','0','0',20,40),
    50: ('WW Zirk.Pumpe Nachl.Zeit (Sec)','2','0','0',0,600),
    51: ('WW Zirk.Pumpe Schaltuhr','1','0','1',0,1),
    249: ('HKR Party RLT min.','1','0','0',20,40),
    199: ('MKR1 Aktiviert','1','0','0',0,2),
    222: ('MKR2 Aktiviert','1','0','0',0,2),
    200: ('MKR1 Soll_Raum','4','1','1',10,25),
    202: ('MKR1 Aufheiztemp. (K)','4','1','0',1,10),
    203: ('MKR1 Absenktemp. (K)','4','1','0',-10,-1),
    223: ('MKR2 Soll_Raum','4','1','1',10,25),
    225: ('MKR2 Aufheiztemp. (K)','4','1','0',1,10),
    226: ('MKR2 Absenktemp. (K)','4','1','0',-10,-1),
    76: ('HKR Heizgrenze','1','0','0',0,45),
    79: ('HKR RLT_max','4','1','0',10,60),
    80: ('HKR RLT Soll_oHG (Heizkurve)','4','1','1',15,40),
    81: ('HKR RLT Soll_0 (Heizkurve)','4','1','1',20,50),
    82: ('HKR RLT Soll_uHG (Heizkurve)','4','1','1',25,60),
    83: ('WW Normaltemp.','4','1','0',10,75),
    85: ('WW Minimaltemp.','4','1','0',5,45),
    347: ('WW Normaltemp_Gw_max','1','0','0',45,75),
}


def fixture(number, value, *, change=None):
    name,length,tp,bit,lo,hi=META[number]
    body=f'SP,NR={number},ID={number},NAME={name},LEN={length},TP={tp},BIT={bit},VAL={value},MAX={hi},MIN={lo},WR=1,US=1'
    if change:
        body=change(body)
    payload=('~'+body+';\r\n').encode('ascii')
    return NORMAL+bytes([len(payload)])+payload+bytes([checksum(NORMAL,len(payload),payload)])


class CodecTests(unittest.TestCase):
    def test_new_metadata_and_read_only_dependencies(self):
        for n,v in ((76,18),(80,25),(81,30),(82,40),(83,50)):
            self.assertEqual(CODEC.response(fixture(n,v),n).value,v)
            self.assertEqual(CODEC.request(n,v),f'SP,NR={n},VAL={v}'.encode())
            with self.assertRaises(ValueError):
                CODEC.response(fixture(n,v,change=lambda s:s.replace('WR=1','WR=0')),n)
        for n,v in ((79,55),(85,15),(347,60)):
            self.assertEqual(CODEC.dependency_request(n),f'SP,NR={n}'.encode())
            self.assertEqual(CODEC.dependency_response(fixture(n,v),n).value,v)
            if n == 85:
                continue  # Also an independently gated trial target.
            for value in (None,v):
                with self.assertRaises(ValueError):
                    CODEC.request(n,value)
        for n in (3,69,76,80,83,415):
            with self.assertRaises(ValueError):
                CODEC.dependency_request(n)


class ExtendedRuntimeTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/'journal.sqlite3'
        self.journal=RuntimeJournal.initialize(self.path,endpoint_binding('entry','offline',502),actor='admin')
        self.hass=hub_tests.FakeHass()
        hub,_=hub_tests.HubTests().make_hub()
        self.runtime=NativeWriteRuntime(self.hass,self.journal,_engine=hub._engine)
        self.runtime._supervised_endpoint=('entry','offline',502)
        self.addAsyncCleanup(self.runtime.async_shutdown)
        self.entry=types.SimpleNamespace(entry_id='entry',data={'host':'offline','port':502,'native_control_preview':True})
        self.hass.config_entries=types.SimpleNamespace(async_get_entry=lambda e:self.entry if e=='entry' else None)
        async def lookup(actor):
            return types.SimpleNamespace(id=actor,is_active=True,is_admin=actor=='admin')
        self.hass.auth=types.SimpleNamespace(async_get_user=lookup)
        self.admin=types.SimpleNamespace(user_id='admin')

    def enable(self,n,lo,hi):
        self.entry.data.update({f'native_stage_{n}':True,f'native_min_{n}':str(lo),
                                f'native_max_{n}':str(hi),f'native_enable_customer_sp{n}':True,
                                f'native_verify_customer_sp{n}':True})

    async def execute(self,n,old,target,deps=(),after=None,*,denied=False):
        before_frames=[fixture(k,v) for k,v in deps]
        responses=[session_ack(),firmware_frame(),fixture(n,old),*before_frames]
        if denied:
            responses.append(session_ack())
        else:
            responses.extend([fixture(n,target),fixture(n,target)])
            responses.extend(fixture(k,v) for k,v in (deps if after is None else after))
            responses.extend([firmware_frame(),session_ack()])
        wire=Stream(responses)
        with patch('_heliotherm_polling_test.native_write_runtime.NativeFrameCodec.from_installed',return_value=CODEC), patch('_heliotherm_polling_test.native_write_runtime.open_bounded_session',side_effect=lambda host,port,codec,deadline:BoundedNativeSession(BoundedNativeExchange(wire,codec),deadline)):
            result=await self.runtime.async_request_change(n,target,context=self.admin)
        return result,wire

    async def test_all_new_trials_round_trip(self):
        cases=((76,18,19,()),(80,24,25,((81,30),(82,40),(79,55))),
               (81,30,31,((80,24),(82,40),(79,55))),
               (82,40,41,((80,24),(81,30),(79,55))),
               (83,50,51,((85,15),(347,55))))
        for n,old,target,deps in cases:
            self.enable(n,old,target)
            for a,b in ((old,target),(target,old)):
                result,wire=await self.execute(n,a,b,deps)
                self.assertEqual(result.outcome,Outcome.CONFIRMED)
                self.assertEqual(result.observed,b)
                setters=[c for c in wire.sent if b',VAL=' in c]
                self.assertEqual(setters,[f'SP,NR={n},VAL={b}'.encode()])
                self.assertEqual(wire.sent.count(b'SP,NR=9'),2)
                for k,v in deps:
                    self.assertEqual(wire.sent.count(f'SP,NR={k}'.encode()),2)
        self.assertEqual(self.journal.snapshot()['confirmed'],10)
        self.assertFalse(self.journal.snapshot()['reconciliation_required'])

    async def test_sprint9_customer_trials_round_trip(self):
        cases=((200,20,20.5,((199,2),)),(202,3,4,((199,2),)),
               (203,-4,-3,((199,2),)),(223,20,20.5,((222,2),)),
               (225,3,4,((222,2),)),(226,-4,-3,((222,2),)),
               (13,1,4,()),(50,60,61,()),(51,0,1,()),(249,30,31,()))
        for n,old,target,deps in cases:
            self.enable(n,old,target)
            for a,b in ((old,target),(target,old)):
                result,wire=await self.execute(n,a,b,deps)
                self.assertEqual(result.outcome,Outcome.CONFIRMED)
                self.assertEqual(result.observed,Decimal(str(b)))
                self.assertEqual([c for c in wire.sent if b',VAL=' in c],
                                 [f'SP,NR={n},VAL={b}'.encode()])
        self.assertEqual(self.journal.snapshot()['confirmed'],20)

    async def test_sprint11(self):
        for n,old,deps in ((49,60,()),(85,35,((83,50),(347,55))),
                           (250,30,((199,2),)),(251,30,((222,2),))):
            self.enable(n,old,old+1)
            key=f'native_verify_customer_sp{n}'
            self.entry.data[key]=False
            with self.assertRaises((PermissionError,ValueError)):
                await self.runtime.async_request_change(n,old+1,context=self.admin)
            self.entry.data[key]=True
            for a,b in ((old,old+1),(old+1,old)):
                result,wire=await self.execute(n,a,b,deps)
                self.assertEqual(result.outcome,Outcome.CONFIRMED)
                self.assertEqual([c for c in wire.sent if b',VAL=' in c],
                                 [f'SP,NR={n},VAL={b}'.encode()])
                for k,_ in deps:
                    self.assertEqual(wire.sent.count(f'SP,NR={k}'.encode()),2)
            with self.assertRaises(ValueError):
                CODEC.response(fixture(n,old,change=lambda s:s.replace('US=1','US=0')),n)

    async def test_sprint11_dependency_refusals(self):
        for n,deps in ((85,((83,30),(347,55))),(85,((83,56),(347,55))),
                       (250,((199,0),)),(251,((222,1),))):
            self.enable(n,30,31)
            result,wire=await self.execute(n,30,31,deps,denied=True)
            self.assertEqual(result.outcome,Outcome.REJECTED)
            self.assertFalse(any(b',VAL=' in c for c in wire.sent))

    async def test_inactive_mixer_and_review_only_addresses(self):
        for n,dep in ((200,199),(223,222)):
            self.enable(n,20,20.5)
            result,wire=await self.execute(n,20,20.5,((dep,0),),denied=True)
            self.assertEqual(result.outcome,Outcome.REJECTED)
            self.assertFalse(any(b',VAL=' in c for c in wire.sent))
        for n in (221,244,199,222):
            with self.assertRaises(PermissionError):
                await self.runtime.async_request_change(n,1,context=self.admin)
            with self.assertRaises(ValueError):
                CODEC.request(n,1)

    async def test_bad_dependencies_rejected_before_write(self):
        for n,old,target,deps in ((80,24,25,((81,24),(82,40),(79,55))),
                                  (82,40,41,((80,24),(81,30),(79,40))),
                                  (83,50,51,((85,15),(347,50)))):
            self.enable(n,old,target)
            result,wire=await self.execute(n,old,target,deps,denied=True)
            self.assertEqual(result.outcome,Outcome.REJECTED)
            self.assertFalse(any(b',VAL=' in command for command in wire.sent))
            self.assertEqual(wire.sent[-1],b'LOUT')
        self.assertEqual(self.journal.snapshot()['rejected'],3)

    async def test_changed_dependency_blocks_further_transactions(self):
        self.enable(83,50,51)
        result,wire=await self.execute(83,50,51,((85,15),(347,55)),((85,15),(347,54)))
        self.assertEqual(result.outcome,Outcome.UNCERTAIN)
        self.assertTrue(self.journal.snapshot()['reconciliation_required'])
        with self.assertRaises(JournalBlocked):
            await self.execute(83,51,50,((85,15),(347,54)))

    async def wait_pending(self):
        for _ in range(100):
            if self.runtime._engine._customer_ticket is not None:
                return
            await asyncio.sleep(.01)
        self.fail('Customer priority not reserved')

    async def test_wait_priority_and_single_transmission(self):
        self.enable(76,18,19)
        engine=self.runtime._engine
        with engine.exclusive_session() as acquired:
            self.assertTrue(acquired)
            task=asyncio.create_task(self.execute(76,18,19))
            await self.wait_pending()
            self.assertFalse(task.done())
            self.assertEqual(self.journal.snapshot()['reserved'],0)
            with self.assertRaisesRegex(RuntimeError,'already pending'):
                await self.runtime.async_request_change(76,19,context=self.admin)
        # Priority must survive release of the original polling slot.
        self.assertEqual(engine.poll().status,'skipped')
        result,wire=await asyncio.wait_for(task,5)
        self.assertEqual(result.outcome,Outcome.CONFIRMED)
        self.assertEqual([c for c in wire.sent if b',VAL=' in c],[b'SP,NR=76,VAL=19'])
        self.assertEqual(self.journal.snapshot()['confirmed'],1)
        stats=engine.arbitration_snapshot()
        self.assertEqual(stats['requests'],1)
        self.assertEqual(stats['contended'],1)
        self.assertEqual(stats['concurrent_refused'],1)
        self.assertEqual(stats['acquired'],1)
        self.assertGreaterEqual(stats['poll_priority_skips'],1)
        self.assertGreater(stats['last_wait_seconds'],0)
        self.assertFalse(stats['pending'])
        with engine.exclusive_session() as acquired:
            self.assertTrue(acquired)

    async def test_wait_timeout_no_io_and_cleanup(self):
        self.enable(76,18,19)
        engine=self.runtime._engine
        with engine.exclusive_session() as acquired:
            self.assertTrue(acquired)
            with patch('_heliotherm_polling_test.native_write_runtime.monotonic',side_effect=[0,16]), patch('_heliotherm_polling_test.native_write_runtime.open_bounded_session') as factory:
                with self.assertRaisesRegex(TimeoutError,'wait expired'):
                    await self.runtime.async_request_change(76,19,context=self.admin)
                factory.assert_not_called()
            self.assertIsNone(engine._customer_ticket)
            self.assertEqual(self.journal.snapshot()['reserved'],0)
            self.assertEqual(self.runtime.arbitration_diagnostics()['wait_timeouts'],1)
        with engine.exclusive_session() as acquired:
            self.assertTrue(acquired)

    async def test_cancel_before_acquisition(self):
        self.enable(76,18,19)
        engine=self.runtime._engine
        with engine.exclusive_session() as acquired:
            self.assertTrue(acquired)
            with patch('_heliotherm_polling_test.native_write_runtime.open_bounded_session') as factory:
                task=asyncio.create_task(self.runtime.async_request_change(76,19,context=self.admin))
                await self.wait_pending()
                task.cancel()
                with self.assertRaises(asyncio.CancelledError):
                    await task
                factory.assert_not_called()
            self.assertIsNone(engine._customer_ticket)
        self.assertEqual(self.journal.snapshot()['reserved'],0)

    async def test_revalidate_config_and_admin_after_wait(self):
        self.enable(76,18,19)
        engine=self.runtime._engine
        for change in ('configuration','authorization'):
            self.enable(76,18,19)
            with patch('_heliotherm_polling_test.native_write_runtime.open_bounded_session') as factory:
                with engine.exclusive_session() as acquired:
                    self.assertTrue(acquired)
                    task=asyncio.create_task(self.runtime.async_request_change(76,19,context=self.admin))
                    await self.wait_pending()
                    if change=='configuration':
                        self.entry.data['native_enable_customer_sp76']=False
                    else:
                        async def revoked(actor):
                            return types.SimpleNamespace(id=actor,is_active=True,is_admin=False)
                        self.hass.auth.async_get_user=revoked
                    # Release while the patch remains active.
                    # The task cannot run until the next await below.
                    self.assertFalse(task.done())
                with self.assertRaises(PermissionError):
                    await asyncio.wait_for(task,5)
                factory.assert_not_called()
                self.assertIsNone(engine._customer_ticket)
        self.assertEqual(self.journal.snapshot()['reserved'],0)

    @patch('_heliotherm_polling_test.native_write_runtime.NativeFrameCodec.from_installed', return_value=CODEC)
    async def test_cancel_after_submission_retains_lock(self, _codec):
        self.enable(76,18,19)
        engine=self.runtime._engine
        entered=threading.Event()
        release=threading.Event()
        def operation(*args,**kwargs):
            entered.set()
            if not release.wait(5):
                raise RuntimeError('Test gate timed out')
            return 'synthetic completion'
        with patch('_heliotherm_polling_test.native_write_runtime._execute_candidate',side_effect=operation):
            task=asyncio.create_task(self.runtime.async_request_change(76,19,context=self.admin))
            try:
                self.assertTrue(await asyncio.to_thread(entered.wait,3))
                task.cancel()
                with self.assertRaises(asyncio.CancelledError):
                    await task
                self.assertEqual(engine.poll().status,'skipped')
                self.assertIsNotNone(engine._customer_ticket)
                with self.assertRaises(RuntimeError):
                    await self.runtime.async_request_change(76,19,context=self.admin)
            finally:
                release.set()
                if self.runtime._worker.active is not None:
                    await asyncio.shield(self.runtime._worker.active)
        self.assertIsNone(engine._customer_ticket)
        with engine.exclusive_session() as acquired:
            self.assertTrue(acquired)

    async def test_no_opt_in_no_auth_no_specialist_writes(self):
        with patch('_heliotherm_polling_test.native_write_runtime.open_bounded_session') as factory:
            with self.assertRaises(PermissionError):
                await self.runtime.async_request_change(76,19,context=self.admin)
            self.enable(76,18,19)
            with self.assertRaises(PermissionError):
                await self.runtime.async_request_change(76,19,context=types.SimpleNamespace(user_id='member'))
            for n in (3,73,74,75,77,78,79,84,85,86,347,415):
                with self.assertRaises(PermissionError):
                    await self.runtime.async_request_change(n,20,context=self.admin)
            for value in (17,18.5,20):
                with self.assertRaises(ValueError):
                    await self.runtime.async_request_change(76,value,context=self.admin)
            factory.assert_not_called()
        self.assertEqual(self.journal.snapshot()['reserved'],0)


if __name__ == '__main__':
    unittest.main(verbosity=2)
