"""Opt-in actual htheatpump 1.3.2 runtime codec tests; no controller connection."""
from decimal import Decimal
from time import monotonic
import unittest
import test_native_polling  # establish lightweight package without importing HA
import test_native_framing as original
from _heliotherm_polling_test.native_write_transport import NativeFrameCodec, BoundedNativeExchange, BoundedNativeSession


class MemorySocket:
    def __init__(self, data=b''):
        self.data=data;self.sent=[];self.closed=False
    def settimeout(self,t):
        if not 0<t<=60:raise ValueError('timeout')
    def send(self,data):
        self.sent.append(data);return len(data)
    def recv(self,n):
        n=min(n,7)
        result,self.data=self.data[:n],self.data[n:]
        return result
    def close(self):self.closed=True


class ActualRuntimeFramingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.codec=NativeFrameCodec.from_installed()
    def test_request_encoding(self):
        create=original.HtHeatpump.send_request.__globals__['create_request']
        for n,val in [(69,None),(69,Decimal('20.5')),(71,3),(72,-3)]:
            cmd=f'SP,NR={n}'+('' if val is None else ',VAL='+format(Decimal(str(val)),'f'))
            self.assertEqual(self.codec.request(n,val),create(cmd))
    def test_normal_frame_compatible(self):
        f=original.frame()
        self.assertEqual(self.codec.response(f,69).value,Decimal('20.0'))
        self.assertEqual(original.OfflineClient(original.MemorySerial(f)).read_response(),original.BODY)
    def test_actual_checksum_corruption(self):
        f=original.frame()
        with self.assertRaises(ValueError):self.codec.response(f[:-1]+bytes([f[-1]^1]),69)
    def test_actual_weak_header_rejected(self):
        f=original.frame(header=original.WEAK)
        self.assertEqual(original.OfflineClient(original.MemorySerial(f)).read_response(),original.BODY)
        with self.assertRaises(ValueError):self.codec.response(f,69)
    def test_bounded_fragmented_actual_frame(self):
        wire=MemorySocket(original.frame());exchange=BoundedNativeExchange(wire,self.codec)
        self.assertEqual(exchange.exchange(69,deadline=monotonic()+5).value,20)
        self.assertEqual(wire.sent,[self.codec.request(69)])
        exchange.close();self.assertTrue(wire.closed)

    def test_actual_library_session_encoding_and_guarded_lifecycle(self):
        create=original.HtHeatpump.send_request.__globals__['create_request']
        wire=MemorySocket(original.frame('OK')+original.frame()+original.frame('OK'))
        session=BoundedNativeSession(BoundedNativeExchange(wire,self.codec),monotonic()+5)
        session.login();self.assertEqual(session.exchange(69).value,20);session.finish()
        self.assertEqual(wire.sent,[create('LIN'),create('SP,NR=69'),create('LOUT')]);self.assertTrue(wire.closed)

    def test_buffered_frames_and_reconnect_after_eof(self):
        first = original.frame()
        second = original.frame(original.BODY.replace('VAL=20.0', 'VAL=21.0'))
        for cut in (0, 3, 7, len(first) - 1):
            with self.subTest(cut=cut):
                wire = MemorySocket(first[:cut])
                exchange = BoundedNativeExchange(wire, self.codec)
                with self.assertRaises(IOError):
                    exchange.exchange(69, deadline=monotonic() + 5)
                self.assertTrue(wire.closed)
                wire.data = first[cut:]
                with self.assertRaises(IOError):
                    exchange.exchange(69, deadline=monotonic() + 5)
                self.assertEqual(wire.data, first[cut:])
                self.assertEqual(len(wire.sent), 1)

        # Two complete replies in a single buffer, delivered in small fragments.
        wire = MemorySocket(second + first)
        exchange = BoundedNativeExchange(wire, self.codec)
        try:
            self.assertEqual(exchange.exchange(69, deadline=monotonic() + 5).value, 21)
            self.assertEqual(wire.data, first)
            self.assertEqual(exchange.exchange(69, deadline=monotonic() + 5).value, 20)
            self.assertEqual(wire.data, b'')
        finally:
            exchange.close()
        self.assertTrue(wire.closed)

    def test_actual_library_checksum_bad_logout_quarantines(self):
        bad=original.frame('OK');bad=bad[:-1]+bytes([bad[-1]^1])
        wire=MemorySocket(original.frame('OK')+bad)
        session=BoundedNativeSession(BoundedNativeExchange(wire,self.codec),monotonic()+5)
        session.login()
        with self.assertRaises(ValueError):session.finish()
        self.assertTrue(wire.closed)
        with self.assertRaises(RuntimeError):session.exchange(69)
        self.assertEqual(len(wire.sent),2)

if __name__=='__main__':unittest.main(verbosity=2)
