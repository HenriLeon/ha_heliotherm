"""Runtime safety tests with synthetic checksum fixtures and local socketpair only."""
import asyncio
from collections import deque
from contextlib import closing
from decimal import Decimal
from pathlib import Path
import socket
import sqlite3
import tempfile
import threading
from time import monotonic
import types
import unittest
from unittest.mock import patch

from test_native_control_preview import configured, build_status, build_previews, HAError
import test_native_hub as hub_tests
from _heliotherm_polling_test.native_write_transport import NativeFrameCodec, BoundedNativeExchange, BoundedNativeSession, NORMAL, IDENTITIES
from _heliotherm_polling_test.native_write_journal import RuntimeJournal, endpoint_binding, Outcome, Result, JournalBlocked
from _heliotherm_polling_test.native_write_runtime import NativeWriteRuntime, _execute_candidate

# Intentionally synthetic primitives, independent from installed library tests.
def checksum(h, n, p):
    return (sum(h)+n+sum(p)) % 256

CODEC = NativeFrameCodec(lambda command: command.encode('ascii'), checksum, lambda n:n)

def frame(value='20.0', *, number=69, low=None, high=None, header=NORMAL, change=None):
    name,bit=IDENTITIES[number]
    default={69:('10.0','25.0'),71:('1','10'),72:('-10','-1')}[number]
    body=f'SP,NR={number},ID={number},NAME={name},LEN=4,TP=1,BIT={bit},VAL={value},MAX={high or default[1]},MIN={low or default[0]},WR=1,US=1'
    if change:
        body=change(body)
    payload=('~'+body+';\r\n').encode('ascii')
    return header+bytes([len(payload)])+payload+bytes([checksum(header,len(payload),payload)])


def session_ack(body='OK'):
    payload = ('~'+body+';\r\n').encode('ascii')
    return NORMAL + bytes([len(payload)]) + payload + bytes([checksum(NORMAL,len(payload),payload)])


class Stream:
    def __init__(self, chunks=(), short_at=None, fail_at=None, clock=None):
        self.chunks=deque(chunks); self.sent=[]; self.timeouts=[]; self.closed=False
        self.short_at=short_at; self.fail_at=fail_at; self.clock=clock
    def settimeout(self,t):
        assert 0 < t <= 60
        self.timeouts.append(t)
    def send(self,b):
        self.sent.append(b)
        if len(self.sent)==self.fail_at:
            raise TimeoutError('fixture failure')
        return len(b)-1 if len(self.sent)==self.short_at else len(b)
    def recv(self,n):
        if self.clock: self.clock[0]+=1
        if not self.chunks: return b''
        data=self.chunks.popleft()
        if len(data)>n: self.chunks.appendleft(data[n:])
        return data[:n]
    def close(self): self.closed=True


class CodecTests(unittest.TestCase):
    def test_recorded_identities(self):
        for n,v in [(69,'20.5'),(71,'3'),(72,'-3')]:
            self.assertEqual(CODEC.response(frame(v,number=n),n).value,Decimal(v))
            self.assertEqual(CODEC.request(n,Decimal(v)),f'SP,NR={n},VAL={v}'.encode())
    def test_excluded_addresses_and_numeric(self):
        for n,v in [(415,0),(True,1),(69,'20'),(69,20.01),(69,float('nan'))]:
            with self.subTest(n=n,v=v), self.assertRaises(ValueError): CODEC.request(n,v)
    def test_field_and_metadata_rejection(self):
        for before,after in [('ID=69','ID=70'),('NR=69','NR=069'),('HKR Soll_Raum','Wrong'),('BIT=1','BIT=0'),('LEN=4','LEN=1'),('TP=1','TP=0'),('WR=1','WR=0'),('US=1','US=0'),('US=1','US=1,VAL=20'),(',US=1',''),('VAL=20.0','VAL=NaN'),('VAL=20.0','VAL=20.01'),('MIN=10.0','MIN=21'),('MAX=25.0','MAX=26')]:
            with self.subTest(before=before,after=after), self.assertRaises(ValueError):
                CODEC.response(frame(change=lambda s:s.replace(before,after)),69)
    def test_checksum_length_and_header(self):
        f=frame()
        for bad in (f[:-1]+bytes([f[-1]^1]),f[:-1],frame(header=bytes.fromhex('02 fd e0 d0 04 00')),NORMAL+b'\0\0'):
            with self.assertRaises(ValueError): CODEC.response(bad,69)
    def test_fragmented_response_and_single_send(self):
        s=Stream([bytes([b]) for b in frame()]); session=BoundedNativeExchange(s,CODEC)
        self.assertEqual(session.exchange(69,deadline=monotonic()+5).value,20)
        self.assertEqual(s.sent,[b'SP,NR=69']);session.close(); self.assertTrue(s.closed)
    def test_short_send_quarantines(self):
        s=Stream([frame()],short_at=1); e=BoundedNativeExchange(s,CODEC)
        with self.assertRaises(IOError): e.exchange(69,deadline=monotonic()+5)
        self.assertTrue(s.closed)
        with self.assertRaises(IOError): e.exchange(69,deadline=monotonic()+5)
        self.assertEqual(len(s.sent),1)
    def test_expired_deadline_and_late_frame(self):
        clock=[0]; s=Stream([bytes([b]) for b in frame()],clock=clock); e=BoundedNativeExchange(s,CODEC,clock=lambda:clock[0])
        with self.assertRaises(TimeoutError): e.exchange(69,deadline=3)
        self.assertTrue(e.closed)
        with self.assertRaises(IOError): e.exchange(69,deadline=10)
        self.assertEqual(len(s.sent),1)
    def test_weak_header_and_zero_length_quarantine(self):
        for raw in (frame(header=bytes.fromhex('02 fd e0 d0 04 00')), NORMAL+b'\x00'):
            s=Stream([raw]); e=BoundedNativeExchange(s,CODEC)
            with self.assertRaises(ValueError):e.exchange(69,deadline=monotonic()+5)
            self.assertTrue(s.closed)
    def test_local_socket_timeout(self):
        # socketpair never connects to a controller or external network host.
        a,b=socket.socketpair()
        try:
            e=BoundedNativeExchange(a,CODEC)
            started=monotonic()
            with self.assertRaises(TimeoutError): e.exchange(69,deadline=started+.1)
            self.assertTrue(e.closed)
            self.assertLess(monotonic()-started,3)
            b.settimeout(1)
            self.assertEqual(b.recv(256),b'SP,NR=69')
        finally:
            a.close(); b.close()
    def test_local_socket_framing(self):
        a,b=socket.socketpair()
        try:
            b.sendall(frame('20.5'))
            e=BoundedNativeExchange(a,CODEC)
            self.assertEqual(e.exchange(69,deadline=monotonic()+2).value,Decimal('20.5'))
            b.settimeout(1); self.assertEqual(b.recv(256),b'SP,NR=69')
            e.close()
        finally:
            a.close(); b.close()


class JournalAndCoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/'journal.sqlite3';self.binding=endpoint_binding('entry','offline',502)
        self.journal=RuntimeJournal.initialize(self.path,self.binding,actor="test_admin")
        self.hub,self.hp=hub_tests.HubTests().make_hub(); self.engine=self.hub._engine
    def execute(self, replies, *, short_at=None, fail_at=None, value=20.5, limits=(18,22)):
        # Existing scenarios now exercise login and logout too. Parameter-level
        # failure indexes are offset by the single login request.
        s=Stream([session_ack(), *replies, session_ack()],
                 short_at=None if short_at is None else short_at+1,
                 fail_at=None if fail_at is None else fail_at+1)
        def factory(deadline):
            # reservation must exist before any stream opens.
            # Separate read-only connection sees committed pending even during transaction.
            self.assertEqual(self.journal.snapshot()['transaction_state'],'pending')
            self.assertEqual(self.engine.poll().status,'skipped')
            return BoundedNativeSession(BoundedNativeExchange(s,CODEC),deadline)
        result=_execute_candidate(self.engine,self.journal,factory,69,value,limits)
        return result,s
    def test_confirmed_and_reopen(self):
        r,s=self.execute([frame(),frame('20.5'),frame('20.5')])
        self.assertEqual(r.outcome,Outcome.CONFIRMED)
        self.assertEqual(s.sent,[b'LIN',b'SP,NR=69',b'SP,NR=69,VAL=20.5',b'SP,NR=69',b'LOUT'])
        self.assertTrue(s.closed)
        snap=RuntimeJournal(self.path,self.binding).snapshot()
        self.assertEqual(snap['confirmed'],1);self.assertEqual(snap['reserved'],1)
        self.assertFalse(snap['reconciliation_required']);self.assertEqual(snap['last_confirmed_parameter'],69)
    def test_unchanged(self):
        r,s=self.execute([frame()],value=20)
        self.assertEqual(r.outcome,Outcome.UNCHANGED);self.assertEqual(s.sent,[b'LIN',b'SP,NR=69',b'LOUT'])
    def test_failed_pre_read(self):
        r,s=self.execute([b''])
        self.assertEqual(r.outcome,Outcome.REJECTED);self.assertNotIn(b'SP,NR=69,VAL=20.5',s.sent)
        self.assertFalse(self.journal.snapshot()['reconciliation_required'])
    def test_controller_limits(self):
        r,s=self.execute([frame(high='20')])
        self.assertEqual(r.outcome,Outcome.REJECTED);self.assertNotIn(b'SP,NR=69,VAL=20.5',s.sent)
    def test_timeout_after_send_persists_block(self):
        r,s=self.execute([frame()],fail_at=2)
        self.assertEqual(r.outcome,Outcome.UNCERTAIN);self.assertEqual(len(s.sent),3)
        self.assertTrue(RuntimeJournal(self.path,self.binding).snapshot()['reconciliation_required'])
        with self.assertRaises(JournalBlocked):self.execute([frame()])
    def test_short_write_and_no_retry(self):
        r,s=self.execute([frame()],short_at=2)
        self.assertEqual(r.outcome,Outcome.UNCERTAIN);self.assertEqual(len(s.sent),3)
    def test_readback_mismatch(self):
        r,s=self.execute([frame(),frame('20.5'),frame('20.0')])
        self.assertEqual(r.outcome,Outcome.MISMATCH);self.assertTrue(self.journal.snapshot()['reconciliation_required'])
    def test_changed_limits_uncertain(self):
        r,s=self.execute([frame(),frame('20.5'),frame('20.5',high='24')])
        self.assertEqual(r.outcome,Outcome.UNCERTAIN)
    def test_weak_ack_uncertain(self):
        r,s=self.execute([frame(),frame('20.5',header=bytes.fromhex('02 fd e0 d0 04 00'))])
        self.assertEqual(r.outcome,Outcome.UNCERTAIN);self.assertEqual(len(s.sent),3)
    def test_weak_readback_uncertain(self):
        r,s=self.execute([frame(),frame('20.5'),frame('20.5',header=bytes.fromhex('02 fd e0 d0 08 00'))])
        self.assertEqual(r.outcome,Outcome.UNCERTAIN);self.assertEqual(len(s.sent),4)
    def test_busy_or_invalid_no_reservation(self):
        with self.engine.exclusive_session() as acquired:
            self.assertTrue(acquired)
            with self.assertRaises(RuntimeError): self.execute([frame()])
        with self.assertRaises(ValueError):self.execute([frame()],value=23)
        self.assertEqual(self.journal.snapshot()['reserved'],0)
    def test_identity_change_and_missing_storage(self):
        self.assertEqual(RuntimeJournal(self.path,endpoint_binding('entry','other',502)).snapshot()['journal_health'],'unavailable')
        missing=RuntimeJournal(self.path.with_name('missing.db'),self.binding)
        self.assertEqual(missing.snapshot()['journal_health'],'missing');self.assertFalse(missing.path.exists())
        with self.assertRaises(sqlite3.Error):missing.execute_reserved(69,20,lambda: self.fail('unexpected operation'))
        with self.assertRaises(FileExistsError):RuntimeJournal.initialize(self.path,self.binding,actor="test_admin")
    def test_state_audit_disagreement_blocks(self):
        self.execute([frame()],fail_at=2)
        with closing(sqlite3.connect(self.path)) as db, db: db.execute("UPDATE state SET status='clear'")
        self.assertEqual(self.journal.snapshot()['journal_health'],'unavailable')
        with self.assertRaises(JournalBlocked):self.execute([frame()])
    def test_trigger_missing_blocks(self):
        with closing(sqlite3.connect(self.path)) as db, db:db.execute('DROP TRIGGER audit_no_update')
        self.assertEqual(self.journal.snapshot()['journal_health'],'unavailable')
        with self.assertRaises(JournalBlocked):self.execute([frame()])
    def test_failed_completion_keeps_pending(self):
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("CREATE TRIGGER fail_completion BEFORE INSERT ON audit WHEN NEW.event='completed' BEGIN SELECT RAISE(ABORT,'fixture'); END")
        with self.assertRaises(sqlite3.Error):self.execute([frame(),frame('20.5'),frame('20.5')])
        snap=self.journal.snapshot();self.assertEqual(snap['transaction_state'],'pending');self.assertEqual(snap['confirmed'],0)
    def test_exception_after_reservation_keeps_pending(self):
        def operation(): raise KeyboardInterrupt()
        with self.assertRaises(KeyboardInterrupt):self.journal.execute_reserved(69,20,operation)
        self.assertEqual(self.journal.snapshot()['transaction_state'],'pending')
    def test_diagnostics_do_not_mutate_file(self):
        before=self.path.read_bytes();self.journal.snapshot();self.assertEqual(self.path.read_bytes(),before)


class RuntimeLifecycleTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.hub,self.hp=hub_tests.HubTests().make_hub();self.addAsyncCleanup(self.hub.async_shutdown)
        self.hub._hass.config=types.SimpleNamespace(path=lambda *parts:str(Path(self.tmp.name).joinpath(*parts)))
        self.hub.configure_write_runtime('entry','offline',502);self.runtime=self.hub.write_runtime
        self.device={'identifiers':{('ha_heliotherm','test')}}
    async def test_no_provisioning_and_setter_denied(self):
        self.assertFalse(self.runtime._journal.path.exists())
        for entity in build_previews('test',self.hub,self.device,configured()):
            with self.assertRaises(HAError): await entity.async_set_native_value(20)
        self.assertEqual(self.hp.requests,[]);self.assertFalse(self.runtime._journal.path.exists())
    async def test_status_reads_runtime(self):
        status=build_status('test',self.hub,self.device,configured())[0]
        self.assertTrue(status._attr_should_poll)
        await status.async_update()
        attrs=status._attr_extra_state_attributes
        self.assertEqual(attrs['journal_health'],'missing');self.assertIsNone(attrs['confirmed'])
        self.assertEqual(status._attr_native_value,'disabled');self.assertEqual(attrs['approved_parameters'],[])
    async def test_status_healthy_still_denies(self):
        journal=self.runtime._journal;journal.path.parent.mkdir()
        RuntimeJournal.initialize(journal.path,journal.binding,actor="test_admin")
        snap=await self.runtime.async_diagnostics();self.assertEqual(snap['journal_health'],'available')
        with self.assertRaises(PermissionError):await self.runtime.async_request_change(69,20)
        self.assertEqual((await self.runtime.async_diagnostics())['reserved'],0)
    async def test_cancelled_snapshot_shutdown_waits(self):
        entered=threading.Event(); release=threading.Event()
        def snapshot():
            entered.set()
            if not release.wait(5):raise TimeoutError()
            return {'journal_health':'available'}
        self.runtime._journal.snapshot=snapshot
        task=asyncio.create_task(self.runtime.async_diagnostics())
        try:
            self.assertTrue(await asyncio.to_thread(entered.wait,2))
            task.cancel()
            with self.assertRaises(asyncio.CancelledError):await task
            shutdown=asyncio.create_task(self.hub.async_shutdown())
            await asyncio.sleep(0);self.assertFalse(shutdown.done())
            release.set();await asyncio.wait_for(shutdown,3)
            self.assertEqual((await self.runtime.async_diagnostics())['journal_health'],'closed')
        finally:release.set()
    async def test_executor_failure_unknown(self):
        def fail(): raise OSError('fixture')
        self.runtime._journal.snapshot=fail
        self.assertEqual((await self.runtime.async_diagnostics())['journal_health'],'unavailable')
    async def test_path_traversal_rejected(self):
        with self.assertRaises(ValueError):NativeWriteRuntime.create(self.hub._hass,'../escape','offline',502)
    async def test_native_setup_unload(self):
        # Execute actual setup/unload orchestration, with explicit HA stubs.
        import test_modbus_regression as modbus_tests
        from test_native_polling import PollSettings
        ns=modbus_tests.ModbusTests().namespace()
        from _heliotherm_polling_test.native_terms import language
        ns['language'] = language
        hass=self.hub._hass;hass.data={}; events=[]
        hass.config.language = 'en'
        async def forward(entry, platforms): events.append(('setup',list(platforms)))
        async def unload(entry, platforms):
            events.append(('unload',list(platforms)));return True
        hass.config_entries=types.SimpleNamespace(async_forward_entry_setups=forward,async_unload_platforms=unload)
        fresh,_=hub_tests.HubTests().make_hub();fresh._hass=hass
        ns.update(PollSettings=PollSettings,HaHeliothermNativeHub=types.SimpleNamespace(create=lambda *args:fresh),
                  CONF_SCAN_INTERVAL='scan_interval',DEFAULT_NATIVE_SCAN_INTERVAL=60,
                  CONF_NATIVE_DELAY_MS='native_delay_ms',CONF_NATIVE_TIMEOUT='native_timeout',ConfigEntryNotReady=RuntimeError)
        entry=types.SimpleNamespace(entry_id='another_entry',data=dict(name='test',host='offline',port=502,protocol='native_tcp'))
        entry.data['native_parameter_language'] = 'de'
        self.assertTrue(await ns['async_setup_entry'](hass,entry))
        self.assertEqual(fresh.parameter_language, 'de')
        self.assertIs(hass.data['ha_heliotherm']['test']['hub'],fresh)
        self.assertIsNotNone(fresh.write_runtime)
        self.assertFalse(fresh.write_runtime._journal.path.exists())
        self.assertTrue(await ns['async_unload_entry'](hass,entry))
        self.assertEqual((await fresh.write_runtime.async_diagnostics())['journal_health'],'closed')
        self.assertEqual(hass.data['ha_heliotherm'],{})
        self.assertEqual(events,[('setup',ns['NATIVE_PLATFORMS']),('unload',ns['NATIVE_PLATFORMS'])])
    async def test_polling_unchanged_and_no_storage_access(self):
        with patch.object(self.runtime._journal,'snapshot',side_effect=AssertionError('unexpected storage read')):
            self.assertTrue(await self.hub.async_refresh_modbus_data())
        self.assertEqual(self.hub.diagnostics['poll_received'],20)
        self.assertFalse(self.runtime._journal.path.exists())

if __name__=='__main__':unittest.main(verbosity=2)
