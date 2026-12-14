"""Sprint 2B.2 integration tests: no HA service, no physical controller I/O."""
import asyncio
from contextlib import closing
from decimal import Decimal
from functools import partial
import json
from pathlib import Path
import socket
import sqlite3
import tempfile
import threading
from time import monotonic
import types
import unittest
from unittest.mock import patch

from test_native_runtime import CODEC, Stream, frame, session_ack
from test_native_firmware import firmware_frame
import test_native_hub as hub_tests
from _heliotherm_polling_test.native_write_transport import (
    BoundedNativeExchange, BoundedNativeSession, open_bounded_session)
from _heliotherm_polling_test.native_write_journal import (
    RuntimeJournal, endpoint_binding, Outcome, Result, JournalBlocked)
from _heliotherm_polling_test.native_write_runtime import (
    NativeWriteRuntime, RuntimeWorker, _execute_candidate, _reconcile_candidate)


class ConnectionTests(unittest.TestCase):
    def test_numeric_loopback_single_connection(self):
        # Real local TCP only; no external host or controller contacted.
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
            listener.bind(('127.0.0.1',0));listener.listen(1);listener.settimeout(2)
            session = open_bounded_session('127.0.0.1',listener.getsockname()[1],CODEC,monotonic()+3)
            try:
                peer,_ = listener.accept()
                with peer:
                    peer.settimeout(.1)
                    with self.assertRaises(TimeoutError):peer.recv(1)
                    session.close()
                    self.assertEqual(peer.recv(1),b'')
            finally:session.close()

    def test_invalid_or_expired_endpoint_never_opens_socket(self):
        with patch('_heliotherm_polling_test.native_write_transport.socket.socket') as factory:
            for host,port in [('localhost',502),('fe80::1%1',502),('127.0.0.1',True),('127.0.0.1',0)]:
                with self.subTest(host=host,port=port),self.assertRaises(ValueError):
                    open_bounded_session(host,port,CODEC,monotonic()+2)
            for deadline in (monotonic()-1,float('nan'),float('inf')):
                with self.assertRaises(TimeoutError):open_bounded_session('127.0.0.1',502,CODEC,deadline)
            factory.assert_not_called()

    def test_connection_failure_closes_without_retry(self):
        with patch('_heliotherm_polling_test.native_write_transport.socket.socket') as factory:
            stream=factory.return_value;stream.connect.side_effect=TimeoutError('fixture')
            with self.assertRaises(TimeoutError):open_bounded_session('127.0.0.1',502,CODEC,monotonic()+2)
            factory.assert_called_once();stream.connect.assert_called_once();stream.close.assert_called_once()

    def test_expired_after_connect_closes(self):
        clock=[0]
        with patch('_heliotherm_polling_test.native_write_transport.socket.socket') as factory:
            stream=factory.return_value;stream.connect.side_effect=lambda *a:clock.__setitem__(0,4)
            with self.assertRaises(TimeoutError):open_bounded_session('127.0.0.1',502,CODEC,3,clock=lambda:clock[0])
            stream.close.assert_called_once()


class SessionJournalTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/'journal.sqlite3';self.binding=endpoint_binding('entry','offline',502)
        self.journal=RuntimeJournal.initialize(self.path,self.binding,actor='administrator')
        self.hub,self.hp=hub_tests.HubTests().make_hub();self.engine=self.hub._engine

    def factory(self, replies, **kw):
        wire=Stream(replies,**kw)
        def make(deadline):
            self.assertEqual(self.engine.poll().status,'skipped')
            return BoundedNativeSession(BoundedNativeExchange(wire,CODEC),deadline)
        return make,wire

    def execute(self, replies, **kw):
        make,wire=self.factory(replies,**kw)
        result=_execute_candidate(self.engine,self.journal,make,69,20.5,(18,22))
        return result,wire

    def uncertain(self):
        r,w=self.execute([session_ack(),frame()],fail_at=3)
        self.assertEqual(r.outcome,Outcome.UNCERTAIN)
        return self.journal.reconciliation_record()[0]

    def test_login_failure_durable_rejection_without_parameter_io(self):
        r,w=self.execute([session_ack('ERR')]);self.assertEqual(r.outcome,Outcome.REJECTED)
        self.assertEqual(w.sent,[b'LIN']);self.assertTrue(w.closed)
        self.assertEqual(self.journal.snapshot()['rejected'],1)

    def test_failed_logout_after_write_is_uncertain(self):
        r,w=self.execute([session_ack(),frame(),frame('20.5'),frame('20.5'),session_ack('ERR')])
        self.assertEqual(r.outcome,Outcome.UNCERTAIN);self.assertEqual(r.observed,Decimal('20.5'))
        self.assertEqual(w.sent.count(b'SP,NR=69,VAL=20.5'),1)
        self.assertTrue(self.journal.snapshot()['reconciliation_required']);self.assertTrue(w.closed)

    def test_failed_logout_before_write_is_rejected(self):
        r,w=self.execute([session_ack(),frame(high='20'),session_ack('ERR')])
        self.assertEqual(r.outcome,Outcome.REJECTED);self.assertEqual(w.sent,[b'LIN',b'SP,NR=69',b'LOUT'])

    def test_reconciliation_read_only_persistent_actor(self):
        token=self.uncertain();make,w=self.factory([session_ack(),firmware_frame(),frame('20.5'),firmware_frame(),session_ack()])
        observed=_reconcile_candidate(self.engine,self.journal,make,token,Decimal('20.5'),'administrator')
        self.assertEqual(observed,Decimal('20.5'));self.assertEqual(w.sent,[b'LIN',b'SP,NR=9',b'SP,NR=69',b'SP,NR=9',b'LOUT'])
        snapshot=RuntimeJournal(self.path,self.binding).snapshot()
        self.assertFalse(snapshot['reconciliation_required']);self.assertEqual(snapshot['reconciled'],1)
        self.assertEqual(snapshot['uncertain'],1);self.assertEqual(snapshot['last_outcome'],'uncertain')
        self.assertEqual(snapshot['confirmed'],0);self.assertIsNone(snapshot['last_confirmed_parameter'])
        with closing(sqlite3.connect(self.path)) as db:
            event,reason=db.execute('SELECT event,reason FROM audit ORDER BY sequence DESC LIMIT 1').fetchone()
        self.assertEqual(event,'reconciled');self.assertEqual(json.loads(reason),{'actor':'administrator','reviewed':'20.5'})

    def test_stale_token_prevents_session(self):
        self.uncertain();make,w=self.factory([session_ack(),firmware_frame(),frame(),firmware_frame(),session_ack()])
        with self.assertRaises(JournalBlocked):_reconcile_candidate(self.engine,self.journal,make,'wrong',20,'administrator')
        self.assertEqual(w.sent,[]);self.assertTrue(self.journal.snapshot()['reconciliation_required'])

    def test_reconciliation_value_mismatch_remains_blocked(self):
        token=self.uncertain();make,w=self.factory([session_ack(),firmware_frame(),frame(),firmware_frame(),session_ack()])
        with self.assertRaises(JournalBlocked):_reconcile_candidate(self.engine,self.journal,make,token,20.5,'administrator')
        self.assertEqual(w.sent,[b'LIN',b'SP,NR=9',b'SP,NR=69',b'SP,NR=9',b'LOUT']);self.assertTrue(self.journal.snapshot()['reconciliation_required'])
        self.assertEqual(self.journal.snapshot()['reconciled'],0)

    def test_reconciliation_requires_valid_logout(self):
        token=self.uncertain();make,w=self.factory([session_ack(),firmware_frame(),frame(),firmware_frame(),session_ack('ERR')])
        with self.assertRaises(ValueError):_reconcile_candidate(self.engine,self.journal,make,token,20,'administrator')
        self.assertTrue(self.journal.snapshot()['reconciliation_required']);self.assertTrue(w.closed)

    def test_reconciliation_cannot_interrupt_active_polling(self):
        token=self.uncertain();make,w=self.factory([session_ack(),firmware_frame(),frame(),firmware_frame(),session_ack()])
        with self.engine.exclusive_session() as acquired:
            self.assertTrue(acquired)
            with self.assertRaises(RuntimeError):_reconcile_candidate(self.engine,self.journal,make,token,20,'administrator')
        self.assertEqual(w.sent,[]);self.assertTrue(self.journal.snapshot()['reconciliation_required'])

    def test_reconciliation_commit_failure_keeps_block(self):
        token=self.uncertain()
        with closing(sqlite3.connect(self.path)) as db,db:
            db.execute("CREATE TRIGGER fail_recon BEFORE INSERT ON audit WHEN NEW.event='reconciled' BEGIN SELECT RAISE(ABORT,'fixture'); END")
        make,w=self.factory([session_ack(),firmware_frame(),frame(),firmware_frame(),session_ack()])
        with self.assertRaises(sqlite3.Error):_reconcile_candidate(self.engine,self.journal,make,token,20,'administrator')
        self.assertTrue(self.journal.snapshot()['reconciliation_required']);self.assertEqual(self.journal.snapshot()['reconciled'],0)

    def test_pending_can_be_reconciled_without_fabricated_completion(self):
        def fail():raise KeyboardInterrupt()
        with self.assertRaises(KeyboardInterrupt):self.journal.execute_reserved(69,20,fail)
        token=self.journal.reconciliation_record()[0];make,w=self.factory([session_ack(),firmware_frame(),frame(),firmware_frame(),session_ack()])
        _reconcile_candidate(self.engine,self.journal,make,token,20,'administrator')
        snap=self.journal.snapshot();self.assertEqual(snap['reconciled'],1);self.assertIsNone(snap['last_outcome'])
        self.assertFalse(snap['reconciliation_required']);self.assertEqual(snap['reserved'],1)

    def test_reconciliation_token_cannot_be_reused(self):
        token=self.uncertain();make,w=self.factory([session_ack(),firmware_frame(),frame(),firmware_frame(),session_ack()])
        _reconcile_candidate(self.engine,self.journal,make,token,20,'administrator')
        make2,w2=self.factory([session_ack(),firmware_frame(),frame(),firmware_frame(),session_ack()])
        with self.assertRaises(JournalBlocked):_reconcile_candidate(self.engine,self.journal,make2,token,20,'administrator')
        self.assertEqual(w2.sent,[])

    def test_new_fixture_transaction_after_reconciliation_preserves_history(self):
        token=self.uncertain();make,w=self.factory([session_ack(),firmware_frame(),frame(),firmware_frame(),session_ack()])
        _reconcile_candidate(self.engine,self.journal,make,token,20,'administrator')
        result,_=self.execute([session_ack(),frame(),frame('20.5'),frame('20.5'),session_ack()])
        self.assertEqual(result.outcome,Outcome.CONFIRMED)
        snap=self.journal.snapshot();self.assertEqual((snap['reserved'],snap['uncertain'],snap['reconciled'],snap['confirmed']),(2,1,1,1))

    def test_firmware_failure_before_or_after_read_preserves_block(self):
        token=self.uncertain()
        bad=firmware_frame().replace(b'3.1.5',b'3.1.6')  # invalid checksum too
        for replies, expected in (
                ([session_ack(),bad], [b'LIN',b'SP,NR=9']),
                ([session_ack(),firmware_frame(),frame(),bad],
                 [b'LIN',b'SP,NR=9',b'SP,NR=69',b'SP,NR=9'])):
            with self.subTest(expected=expected):
                before=self.path.read_bytes()
                make,w=self.factory(replies)
                with self.assertRaises(ValueError):
                    _reconcile_candidate(self.engine,self.journal,make,token,20,'administrator')
                self.assertEqual(w.sent,expected)
                self.assertTrue(w.closed)
                self.assertEqual(self.path.read_bytes(),before)
                self.assertEqual(self.journal.snapshot()['reconciled'],0)

    def test_deadline_after_logout_preserves_block(self):
        token=self.uncertain()
        make,w=self.factory([session_ack(),firmware_frame(),frame(),firmware_frame(),session_ack()])
        times=iter([0,0,16])
        # Runtime and wire clocks are deliberately independent fixture clocks.
        def factory(deadline):
            session=make(monotonic()+5)
            session._deadline=deadline
            session._exchange._clock=lambda:0
            return session
        with self.assertRaises(TimeoutError):
            _reconcile_candidate(self.engine,self.journal,factory,token,20,'administrator',clock=lambda:next(times))
        self.assertTrue(w.closed)
        self.assertEqual(self.journal.snapshot()['reconciled'],0)
        self.assertTrue(self.journal.snapshot()['reconciliation_required'])

    def supervised(self, replies, previous=20, target=20.5, limits=(20,20.5), number=69):
        make, wire = self.factory(replies)
        result = _execute_candidate(self.engine,self.journal,make,number,target,limits,
                                    supervised_previous=previous)
        return result, wire

    def test_supervised_sp69_confirmed(self):
        r,w=self.supervised([session_ack(),firmware_frame(),frame(),frame('20.5'),
                             frame('20.5'),firmware_frame(),session_ack()])
        self.assertEqual(r.outcome,Outcome.CONFIRMED)
        self.assertEqual(w.sent,[b'LIN',b'SP,NR=9',b'SP,NR=69',
                                 b'SP,NR=69,VAL=20.5',b'SP,NR=69',b'SP,NR=9',b'LOUT'])
        self.assertEqual(self.journal.snapshot()['confirmed'],1)

    def test_supervised_unexpected_previous_rejected(self):
        r,w=self.supervised([session_ack(),firmware_frame(),frame('20.5'),session_ack()])
        self.assertEqual(r.outcome,Outcome.REJECTED)
        self.assertEqual(w.sent,[b'LIN',b'SP,NR=9',b'SP,NR=69',b'LOUT'])

    def test_supervised_bad_firmware_before_setter(self):
        r,w=self.supervised([session_ack(),firmware_frame().replace(b'3.1.5',b'3.1.6')])
        self.assertEqual(r.outcome,Outcome.REJECTED)
        self.assertEqual(w.sent,[b'LIN',b'SP,NR=9'])

    def test_supervised_bad_firmware_after_setter_blocks(self):
        r,w=self.supervised([session_ack(),firmware_frame(),frame(),frame('20.5'),
                             frame('20.5'),firmware_frame().replace(b'3.1.5',b'3.1.6')])
        self.assertEqual(r.outcome,Outcome.UNCERTAIN)
        self.assertEqual(w.sent.count(b'SP,NR=69,VAL=20.5'),1)
        self.assertTrue(self.journal.snapshot()['reconciliation_required'])

    def test_supervised_restoration_separate_transaction(self):
        r,w=self.supervised([session_ack(),firmware_frame(),frame('20.5'),frame(),
                             frame(),firmware_frame(),session_ack()],previous=20.5,target=20)
        self.assertEqual(r.outcome,Outcome.CONFIRMED)
        self.assertEqual(w.sent.count(b'SP,NR=69,VAL=20'),1)

    def test_supervised_rejects_wider_limits_before_io(self):
        make,w=self.factory([])
        with self.assertRaises(PermissionError):
            _execute_candidate(self.engine,self.journal,make,69,20.5,(18,22),
                               supervised_previous=20)
        self.assertFalse(w.sent)
        self.assertEqual(self.journal.snapshot()['reserved'],0)

    def test_old_schema_fails_closed(self):
        with closing(sqlite3.connect(self.path)) as db,db:db.execute('UPDATE metadata SET version=1')
        self.assertEqual(self.journal.snapshot()['journal_health'],'unavailable')
        with self.assertRaises(JournalBlocked):self.journal.execute_reserved(69,20,lambda:self.fail('unexpected I/O'))


class AdminAndWorkerTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/'journal.sqlite3';self.binding=endpoint_binding('entry','offline',502)
        self.journal=RuntimeJournal(self.path,self.binding)
        self.hub,self.hp=hub_tests.HubTests().make_hub();self.hass=self.hub._hass
        async def lookup(actor):
            if actor=='admin':return types.SimpleNamespace(id=actor,is_active=True,is_admin=True)
            if actor=='member':return types.SimpleNamespace(id=actor,is_active=True,is_admin=False)
            if actor=='inactive':return types.SimpleNamespace(id=actor,is_active=False,is_admin=True)
            return None
        self.hass.auth=types.SimpleNamespace(async_get_user=lookup)
        self.runtime=NativeWriteRuntime(self.hass,self.journal)
        self.addAsyncCleanup(self.runtime.async_shutdown)
        self.admin=types.SimpleNamespace(user_id='admin')

    async def test_no_provisioning_without_active_admin_and_confirmation(self):
        for actor,confirm in [(None,True),('member',True),('inactive',True),('unknown',True),('admin',False),('admin',1)]:
            with self.subTest(actor=actor,confirm=confirm),self.assertRaises(PermissionError):
                await self.runtime.async_provision_journal(types.SimpleNamespace(user_id=actor),confirmation=confirm)
        self.assertFalse(self.path.exists());self.assertEqual(self.hp.requests,[])

    async def test_explicit_provisioning_does_not_authorize_or_contact_controller(self):
        self.assertEqual((await self.runtime.async_diagnostics())['journal_health'],'missing')
        snap=await self.runtime.async_provision_journal(self.admin,confirmation=True)
        self.assertEqual(snap['journal_health'],'available');self.assertEqual(snap['reserved'],0)
        with closing(sqlite3.connect(self.path)) as db:
            self.assertEqual(db.execute('SELECT provisioned_by FROM metadata').fetchone(),('admin',))
        with self.assertRaises(PermissionError):await self.runtime.async_request_change(69,20)
        with self.assertRaises(PermissionError):await self.runtime.async_reconcile(self.admin,'token',20,confirmation=True)
        with self.assertRaises(FileExistsError):await self.runtime.async_provision_journal(self.admin,confirmation=True)
        self.assertEqual(self.hp.requests,[])

    async def test_missing_database_after_provisioning_cannot_recreate(self):
        await self.runtime.async_provision_journal(self.admin,confirmation=True)
        self.path.unlink()
        with self.assertRaises(FileExistsError):await self.runtime.async_provision_journal(self.admin,confirmation=True)
        self.assertFalse(self.path.exists());self.assertEqual((await self.runtime.async_diagnostics())['journal_health'],'missing_after_provisioning')

    async def test_provisioning_failure_leaves_marker_and_denies_retry(self):
        with patch.object(RuntimeJournal,'initialize',side_effect=OSError('fixture')):
            with self.assertRaises(OSError):await self.runtime.async_provision_journal(self.admin,confirmation=True)
        self.assertFalse(self.path.exists())
        with self.assertRaises(FileExistsError):await self.runtime.async_provision_journal(self.admin,confirmation=True)

    async def test_admin_reconciliation_fixture_through_runtime_worker(self):
        await self.runtime.async_provision_journal(self.admin,confirmation=True)
        self.journal.execute_reserved(69,20.5,lambda:Result(Outcome.UNCERTAIN,requested=Decimal('20.5')))
        wire=Stream([session_ack(),firmware_frame(),frame('20.5'),firmware_frame(),session_ack()])
        fixture=NativeWriteRuntime(self.hass,self.journal,_engine=self.hub._engine,
            _session_factory=lambda deadline:BoundedNativeSession(BoundedNativeExchange(wire,CODEC),deadline))
        self.addAsyncCleanup(fixture.async_shutdown)
        token,number,requested,state=await fixture.async_review_reconciliation(self.admin,confirmation=True)
        self.assertEqual((number,requested,state),(69,Decimal('20.5'),'uncertain'))
        for actor in ('member','inactive','unknown'):
            with self.assertRaises(PermissionError):
                await fixture.async_reconcile(types.SimpleNamespace(user_id=actor),token,20.5,confirmation=True)
        self.assertEqual(wire.sent,[])
        value=await fixture.async_reconcile(self.admin,token,20.5,confirmation=True)
        self.assertEqual(value,Decimal('20.5'));self.assertEqual(wire.sent,[b'LIN',b'SP,NR=9',b'SP,NR=69',b'SP,NR=9',b'LOUT'])
        self.assertEqual((await fixture.async_diagnostics())['reconciled'],1)
        with self.assertRaises(PermissionError):await fixture.async_request_change(69,20.5)

    async def test_worker_cancellation_keeps_session_lock_until_persistent_completion(self):
        await self.runtime.async_provision_journal(self.admin,confirmation=True)
        entered=threading.Event();release=threading.Event()
        wire=Stream([session_ack(),frame(),frame('20.5'),frame('20.5'),session_ack()])
        def make(deadline):
            entered.set()
            if not release.wait(5):raise TimeoutError('fixture')
            return BoundedNativeSession(BoundedNativeExchange(wire,CODEC),deadline)
        task=asyncio.create_task(self.runtime._worker.run(partial(_execute_candidate,self.hub._engine,self.journal,make,69,20.5,(18,22))))
        try:
            self.assertTrue(await asyncio.to_thread(entered.wait,2))
            task.cancel()
            with self.assertRaises(asyncio.CancelledError):await task
            self.assertEqual(self.journal.snapshot()['transaction_state'],'pending')
            self.assertEqual(self.hub._engine.poll().status,'skipped')
            with self.assertRaises(RuntimeError):await self.runtime._worker.run(lambda:None)
            shutdown=asyncio.create_task(self.runtime.async_shutdown())
            await asyncio.sleep(0);self.assertFalse(shutdown.done())
            release.set();await asyncio.wait_for(shutdown,3)
            self.assertEqual(self.runtime._worker.last_result.outcome,Outcome.CONFIRMED)
            self.assertEqual(self.journal.snapshot()['confirmed'],1)
            self.assertEqual(wire.sent.count(b'SP,NR=69,VAL=20.5'),1)
        finally:release.set()

    async def test_worker_expiry_before_executor_start(self):
        class DeferredHass:
            async def async_add_executor_job(self,fn,*args):
                await asyncio.sleep(.03)
                return fn(*args)
        worker=RuntimeWorker(DeferredHass())
        with self.assertRaises(TimeoutError):await worker.run(lambda:self.fail('expired I/O'),start_timeout=.01)
        self.assertIsNone(worker.active);await worker.shutdown()

    async def test_worker_shutdown_waits_and_rejects_later_operations(self):
        self.assertEqual(await self.runtime._worker.run(lambda:42),42)
        self.assertEqual(self.runtime._worker.last_result,42);self.assertIsNone(self.runtime._worker.active)
        await self.runtime.async_shutdown()
        with self.assertRaises(RuntimeError):await self.runtime._worker.run(lambda:None)
        with self.assertRaises(PermissionError):await self.runtime.async_provision_journal(self.admin,confirmation=True)


if __name__=='__main__':unittest.main(verbosity=2)
