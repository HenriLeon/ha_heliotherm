"""Synthetic circulation controller. No network."""
from contextlib import nullcontext
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from test_native_hub import FakeHass
from _heliotherm_polling_test import native_circulation as c
from _heliotherm_polling_test.native_write_runtime import RuntimeWorker


def fixture():
    slots = [dict(slot=i, start=a, end=b, state=int(i==1)) for i,(a,b) in enumerate(
        [('00:00','06:00'),('06:00','08:00'),('08:00','24:00')]+[('24:00','24:00')]*4)]
    return dict(program=dict(index=1,name='Zirkulationspumpe',days=7,slots=7,
                             states=2,step_minutes=15),
                week=[dict(day=i, entries=deepcopy(slots)) for i in range(7)])


class Controller:
    def __init__(self):
        self.data=fixture()
        self.writes=[]
        self.responses=[]
        self.fail=0
        self.corrupt=False

    def send_request(self, cmd):
        if cmd=='PRL':
            self.responses=['SUM=2','PRI0,NAME=Warmwasser,EAD=7,NOS=2,STE=15,NOD=7',
                            'PRI1,NAME=Zirkulationspumpe,EAD=7,NOS=2,STE=15,NOD=7']
        else:
            f=c._fields(cmd,'PRE')
            s=self.data['week'][int(f['DAY'])]['entries'][int(f['EV'])]
            self.responses=[cmd+',ST={state},BEG={start},END={end}'.format(**s)]

    def read_response(self):
        return self.responses.pop(0)

    def write(self,day,slot):
        self.writes.append((day,slot['slot']))
        self.data['week'][day]['entries'][slot['slot']]=deepcopy(slot)
        if self.fail==len(self.writes):
            raise TimeoutError
        if self.corrupt:
            self.data['week'][0]['entries'][6]['state']=1


class TestCirculation(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        tmp=TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.r=Mock(_closed=False,_supervised_endpoint=('entry','offline',502))
        self.r._worker=RuntimeWorker(FakeHass())
        self.r._journal.path=Path(tmp.name)/'journal.sqlite3'
        self.r._journal.binding='fixture'
        self.r._journal.snapshot.return_value=dict(journal_health='available',transaction_state='clear')
        self.r._engine.exclusive_session.return_value=nullcontext(True)
        self.hp=Controller()
        self.session=Mock()
        self.session.exchange.return_value.value=1
        for name,value in [('Channel',self.hp),('open_bounded_session',self.session)]:
            p=patch.object(c,name,return_value=value)
            p.start()
            self.addCleanup(p.stop)
        codec=patch.object(c.NativeFrameCodec,'from_installed',return_value=None)
        codec.start()
        self.addCleanup(codec.stop)
        self.before=fixture()
        c.offer(self.r,'admin',self.before)
        self.change=dict(day=3,edge='start',delta=15,edit_token=self.before['edit_token'])

    async def submit(self):
        return (await c.apply_change(self.r,'admin',self.change))['outcome']

    async def test_confirmation_and_replay(self):
        self.assertEqual(await self.submit(),'confirmed')
        self.assertEqual(self.hp.writes,[(3,1),(3,0)])
        self.assertEqual(self.hp.data['week'][3]['entries'][1]['start'],'06:15')
        self.assertEqual(await self.submit(),'stale')
        self.assertFalse(c._marker(self.r).exists())
        self.assertTrue(c._marker(self.r).with_suffix('.confirmed').exists())
        self.session.close.assert_called_once()

    async def test_first_write_lost_ack(self):
        self.hp.fail=1
        self.assertEqual(await self.submit(),'uncertain')
        self.assertEqual(len(self.hp.writes),1)
        self.assertTrue(c._marker(self.r).exists())
        c.offer(self.r,'admin',self.before)
        self.change['edit_token']=self.before['edit_token']
        self.assertEqual(await self.submit(),'blocked')
        self.assertEqual(len(self.hp.writes),1)

    async def test_second_write_lost_ack(self):
        self.hp.fail=2
        self.assertEqual(await self.submit(),'uncertain')
        self.assertEqual(len(self.hp.writes),2)
        self.assertTrue(c._marker(self.r).exists())

    async def test_unrelated_day_changed(self):
        self.hp.data['week'][6]['entries'][2]['state']=1
        self.assertEqual(await self.submit(),'stale')
        self.assertFalse(self.hp.writes)

    async def test_timer_off(self):
        self.session.exchange.return_value.value=0
        self.assertEqual(await self.submit(),'stale')
        self.assertFalse(self.hp.writes)

    async def test_bad_readback(self):
        self.hp.corrupt=True
        self.assertEqual(await self.submit(),'uncertain')
        self.assertTrue(c._marker(self.r).exists())

    async def test_actor_and_expiry(self):
        self.assertEqual((await c.apply_change(self.r,'other',self.change))['outcome'],'stale')
        a,t,_,b=self.r.circulation_offer
        self.r.circulation_offer=a,t,monotonic()-1,b
        self.assertEqual(await self.submit(),'stale')
        self.assertFalse(self.hp.writes)

    async def test_journal_busy(self):
        self.r._journal.snapshot.return_value['transaction_state']='pending'
        self.assertEqual(await self.submit(),'refused')
        self.assertFalse(self.hp.writes)

    async def test_engine_busy(self):
        self.r._engine.exclusive_session.return_value=nullcontext(False)
        self.assertEqual(await self.submit(),'refused')
        self.assertFalse(self.hp.writes)

    def test_all_days_edges_and_inverse(self):
        for d in range(7):
            for edge in ('start','end'):
                for delta in (-15,15):
                    target,order=c.plan(fixture(),d,edge,delta)
                    self.assertEqual(c.plan(target,d,edge,-delta)[0],fixture())
                    self.assertEqual(len(set(order)),2)

    def test_reject_unsupported(self):
        for key,value in [('name','Heizung'),('index',0),('slots',5),('step_minutes',30)]:
            data=fixture()
            data['program'][key]=value
            with self.assertRaises(ValueError):
                c.plan(data,0,'start',15)
        for args in [(7,'start',15),(0,'end',0),(0,'state',15),(False,'start',15)]:
            with self.assertRaises(ValueError):
                c.plan(fixture(),*args)
        data=fixture()
        data['week'][0]['entries'][0]['end']='06:15'
        with self.assertRaises(ValueError):
            c.plan(data,0,'start',15)


class WireTests(unittest.TestCase):
    def setUp(self):
        self.io=Mock()
        self.io._codec._create.side_effect=lambda s:s.encode()
        self.io._stream.send.side_effect=len
        self.io._read_exact.side_effect=[c.NORMAL+b'\x01',b'xx']
        self.channel=c.Channel(SimpleNamespace(_exchange=self.io,_deadline=monotonic()+3))

    def test_exact_address(self):
        expected='PRE,PR=1,DAY=4,EV=1,ST=1,BEG=06:00,END=08:00'
        self.io._codec._body.return_value=expected
        self.channel.write(4,fixture()['week'][4]['entries'][1])
        self.io._stream.send.assert_called_once_with(expected.encode())

    def test_wrong_ack(self):
        self.io._codec._body.return_value='PRE,PR=1,DAY=5,EV=1,ST=1,BEG=06:00,END=08:00'
        with self.assertRaises(IOError):
            self.channel.write(4,fixture()['week'][4]['entries'][1])
        self.io._stream.send.assert_called_once()

    def test_no_short_send_retry(self):
        self.io._stream.send.side_effect=lambda _:1
        with self.assertRaises(IOError):
            self.channel.write(4,fixture()['week'][4]['entries'][1])
        self.io._stream.send.assert_called_once()

    def test_reject_other_programs_and_nonqueries(self):
        for value in ('PRE,PR=0,DAY=1,EV=1','PRE,PR=1,DAY=2,EV=1,ST=1','SP,NR=51,VAL=1'):
            with self.assertRaises(ValueError):
                self.channel.send_request(value)
        self.io._stream.send.assert_not_called()


if __name__=='__main__':
    unittest.main()
