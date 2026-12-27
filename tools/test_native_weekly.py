"""Synthetic schedule tests. Never contact a controller."""
import unittest
from copy import deepcopy
from types import SimpleNamespace
import test_native_circulation as base
from _heliotherm_polling_test import native_weekly as w, native_circulation as c


def sample(i):
    data = base.fixture()
    data['program'].update(index=i, name=w.PROGRAMS[i], states=3 if i else 2)
    if i == 0:
        for row in data['week']:
            for s in row['entries']:
                s.update(start='24:00' if s['slot'] else '00:00', end='24:00',
                         state=int(s['slot']==0))
    return data


class Weekly(unittest.IsolatedAsyncioTestCase):
    setUp = base.TestCirculation.setUp

    def prepare(self, i, mixer_type=2):
        self.hp.data = sample(i)
        self.r.weekly_offers = {}
        self.session.read_dependency.return_value.value = mixer_type
        old = self.hp.send_request
        def request(cmd):
            old(cmd)
            if cmd == 'PRL':
                self.hp.responses[0] = 'SUM=5'
                for n in (2,3,4):
                    self.hp.responses.append(f'PRI{n},NAME={w.PROGRAMS[n]},EAD=7,NOS=3,STE=15,NOD=7')
            else:
                self.assertTrue(cmd.startswith(f'PRE,PR={i},'))
        self.hp.send_request = request
        hub = SimpleNamespace(parameter_index={n:SimpleNamespace(kind='SP',number=n,key=n)
                                               for n in (199,222)}, data={199:2,222:mixer_type})
        snap = deepcopy(self.hp.data)
        w.offer(self.r,hub,'user',snap)
        self.assertEqual(bool(snap.get('schedule_only')), i == 4 and mixer_type != 2)
        return dict(program=i, day=6, move='last' if not i else '1:15',edit_token=snap['edit_token'])

    async def test_confirmation_and_replay(self):
        for i in w.PROGRAMS:
            data = self.prepare(i)
            original = deepcopy(self.hp.data)
            self.hp.writes.clear()
            self.assertEqual((await w.apply_change(self.r,'other',data))['outcome'],'stale')
            self.assertFalse(self.hp.writes)
            self.assertEqual((await w.apply_change(self.r,'user',data))['outcome'],'confirmed')
            self.assertEqual(self.hp.data,w.plan(original,6,data['move'])[0])
            self.assertEqual((await w.apply_change(self.r,'user',data))['outcome'],'stale')
            self.assertEqual(self.hp.writes,[(6,2),(6,1)] if i else [(6,0),(6,1)])
            if i in w.MIXERS:
                self.session.read_dependency.assert_called_with(w.MIXERS[i])
            self.hp.send_request = base.Controller.send_request.__get__(self.hp)

    async def test_stored_mixer_two(self):
        data = self.prepare(4, 0)
        self.assertEqual((await w.apply_change(self.r,'user',data))['outcome'],'confirmed')
        self.assertEqual(self.hp.writes,[(6,2),(6,1)])
        self.assertEqual(self.session.read_dependency.call_count,2)
        self.session.read_dependency.assert_called_with(222)
        self.session.exchange.assert_not_called()

    async def test_circuit_changed_after_preview(self):
        data = self.prepare(4, 1)
        self.session.read_dependency.return_value.value=2
        self.assertEqual((await w.apply_change(self.r,'user',data))['outcome'],'stale')
        self.assertFalse(self.hp.writes)

    async def test_changed_week(self):
        data = self.prepare(2)
        self.hp.data['week'][0]['entries'][6]['state']=1
        self.assertEqual((await w.apply_change(self.r,'user',data))['outcome'],'stale')
        self.assertFalse(self.hp.writes)

    async def test_inactive(self):
        data = self.prepare(3)
        self.session.read_dependency.return_value.value=0
        self.assertEqual((await w.apply_change(self.r,'user',data))['outcome'],'stale')
        self.assertFalse(self.hp.writes)

    async def test_interruption_blocks_all(self):
        data = self.prepare(0)
        self.hp.fail=1
        self.assertEqual((await w.apply_change(self.r,'user',data))['outcome'],'uncertain')
        self.assertEqual((await c.apply_change(self.r,'admin',self.change))['outcome'],'blocked')
        self.assertEqual(len(self.hp.writes),1)

    async def test_expired(self):
        data = self.prepare(0)
        actor,token,_,before,mixer_type=self.r.weekly_offers[0]
        self.r.weekly_offers[0]=(actor,token,0,before,mixer_type)
        self.assertEqual((await w.apply_change(self.r,'user',data))['outcome'],'stale')
        self.assertFalse(self.hp.writes)


class Layout(unittest.TestCase):
    def test_inverse(self):
        for i in w.PROGRAMS:
            before=sample(i)
            for day in range(7):
                for key,slots,order in w.options(before['week'][day]['entries']):
                    after,_=w.plan(before,day,key)
                    self.assertEqual(len(set(order)),2)
                    self.assertTrue(any(w.plan(after,day,k)[0]==before for k,_,_ in w.options(slots)))

    def test_ambiguous(self):
        for change in (dict(start='00:00'),dict(state=2),dict(start='06:01'),dict(slot=4)):
            data=sample(2)
            data['week'][1]['entries'][1].update(change)
            with self.assertRaises(ValueError):
                w.plan(data,1,'0:15')
        data=sample(2)
        data['week'][0]['entries'][1]['state']=0
        self.assertEqual(w.options(data['week'][0]['entries']),[])

    def test_mixer_blocked(self):
        for i in w.MIXERS:
            data=sample(i)
            w.offer(SimpleNamespace(),SimpleNamespace(parameter_index={}), 'admin', data)
            self.assertEqual(data['edit_blocked'],'mixer')
            self.assertNotIn('edit_token',data)

    def test_identity(self):
        for change in (dict(name='other'),dict(index=1),dict(states=4),dict(step_minutes=30)):
            data=sample(2)
            data['program'].update(change)
            with self.assertRaises(ValueError):
                w.plan(data,0,'0:15')


if __name__=='__main__':
    unittest.main()
