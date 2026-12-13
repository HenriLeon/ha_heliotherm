import unittest
from simulate_native_protocol import *

BODY = 'SP,NR=69,ID=69,NAME=HKR Soll_Raum,LEN=4,TP=1,BIT=1,VAL=20.0,MAX=25.0,MIN=10.0,WR=1,US=1'

def frame(value='20.0', **kwargs):
    return fixture_frame(BODY.replace('VAL=20.0', 'VAL='+value), **kwargs)

class ProtocolTests(unittest.TestCase):
    def sim(self, replies, **kw):
        wire = FixtureWire(replies, **kw)
        return ProtocolSimulation(wire, approved={('SP',69)}, limits={('SP',69):(18,22)})
    def test_confirmed(self):
        s = self.sim([frame(),frame('20.5'),frame('20.5')]); self.assertEqual(s.execute(69,20.5).outcome,Outcome.CONFIRMED)
        self.assertEqual(s.wire.events,['SP,NR=69','SP,NR=69,VAL=20.5','SP,NR=69'])
    def test_unchanged(self):
        s=self.sim([frame()]); self.assertEqual(s.execute(69,20).outcome,Outcome.UNCHANGED); self.assertEqual(len(s.wire.events),1)
    def test_deny(self):
        s=ProtocolSimulation(FixtureWire([])); self.assertEqual(s.execute(69,20.5).outcome,Outcome.REJECTED); self.assertFalse(s.wire.events)
    def test_short_write(self):
        s=self.sim([frame()],short_at=2); self.assertEqual(s.execute(69,20.5).outcome,Outcome.UNCERTAIN); self.assertTrue(s.blocked); self.assertEqual(len(s.wire.events),2)
    def test_exception(self):
        s=self.sim([frame()],fail_at=2); self.assertEqual(s.execute(69,20.5).outcome,Outcome.UNCERTAIN)
    def test_bad_checksum(self):
        f=frame(); s=self.sim([frame(),f[:-1]+bytes([f[-1]^1])]); self.assertEqual(s.execute(69,20.5).outcome,Outcome.UNCERTAIN)
    def test_weak_ack(self):
        s=self.sim([frame(),frame('20.5',header=next(iter(WEAK))),frame('20.5')]); self.assertEqual(s.execute(69,20.5).outcome,Outcome.CONFIRMED)
    def test_weak_readback(self):
        s=self.sim([frame(),frame('20.5'),frame('20.5',header=next(iter(WEAK)))]); self.assertEqual(s.execute(69,20.5).outcome,Outcome.UNCERTAIN)
    def test_identity(self):
        for a,b in [('NR=69','NR=71'),('ID=69','ID=71'),('HKR Soll_Raum','Other')]:
            with self.subTest(a=a), self.assertRaises(ValueError): parse_frame(fixture_frame(BODY.replace(a,b)),69)
    def test_fields(self):
        for body in [BODY+',VAL=20',BODY.replace(',MIN=10.0',''),BODY+',OTHER=1']:
            with self.assertRaises(ValueError): parse_frame(fixture_frame(body),69)
    def test_numeric(self):
        for v in ['NaN','Infinity','2e1','20.01','26']:
            with self.assertRaises(ValueError): parse_frame(frame(v),69)
    def test_limits(self):
        s=self.sim([fixture_frame(BODY.replace('MAX=25.0','MAX=20.0'))]); self.assertEqual(s.execute(69,20.5).outcome,Outcome.REJECTED)
    def test_mismatch_and_block(self):
        s=self.sim([frame(),frame('20.5'),frame()]); self.assertEqual(s.execute(69,20.5).outcome,Outcome.MISMATCH); self.assertEqual(s.execute(69,21).outcome,Outcome.REJECTED); self.assertEqual(len(s.wire.events),3)
    def test_ack_mismatch(self):
        s=self.sim([frame(),frame(),frame('20.5')]); self.assertEqual(s.execute(69,20.5).outcome,Outcome.MISMATCH)
    def test_length(self):
        for f in [b'x'*264,frame()[:-1],frame()+b'x',HEADER+b'\0'+b'abc']:
            with self.assertRaises(ValueError): parse_frame(f,69)
    def test_deadline(self):
        s=self.sim([frame(),frame('20.5')]); ticks=iter([0,1,2,3,16]); s.clock=lambda:next(ticks); self.assertEqual(s.execute(69,20.5).outcome,Outcome.UNCERTAIN); self.assertTrue(s.blocked)
    def test_offset_candidates(self):
        for n,name,old,new,lo,hi in [(71,'HKR Aufheiztemp. (K)',3,4,1,10),(72,'HKR Absenktemp. (K)',-3,-4,-10,-1)]:
            with self.subTest(n=n):
                def reply(v):
                    return fixture_frame(f'SP,NR={n},ID={n},NAME={name},LEN=4,TP=1,BIT=0,VAL={v},MAX={hi},MIN={lo},WR=1,US=1')
                wire=FixtureWire([reply(old),reply(new),reply(new)])
                sim=ProtocolSimulation(wire,approved={('SP',n)},limits={('SP',n):(lo,hi)})
                self.assertEqual(sim.execute(n,new).outcome,Outcome.CONFIRMED)
    def test_changed_limits(self):
        s=self.sim([frame(),frame('20.5'),fixture_frame(BODY.replace('MAX=25.0','MAX=24.0').replace('VAL=20.0','VAL=20.5'))])
        self.assertEqual(s.execute(69,20.5).outcome,Outcome.UNCERTAIN)
        self.assertTrue(s.blocked)
    def test_weak_preread(self):
        s=self.sim([frame(header=next(iter(WEAK)))])
        self.assertEqual(s.execute(69,20.5).outcome,Outcome.REJECTED)
        self.assertEqual(len(s.wire.events),1)
    def test_no_real_transport(self):
        with self.assertRaises(TypeError): ProtocolSimulation(object())

if __name__=='__main__': unittest.main(verbosity=2)
