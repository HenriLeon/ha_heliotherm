"""Opt-in actual htheatpump 1.3.2 runtime codec tests; no controller connection."""
from decimal import Decimal
from time import monotonic
import unittest
import test_native_polling  # establish lightweight package without importing HA
import test_native_framing as original
from _heliotherm_polling_test.native_write_transport import NativeFrameCodec, BoundedNativeExchange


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

if __name__=='__main__':unittest.main(verbosity=2)
