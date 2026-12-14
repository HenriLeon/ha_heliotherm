"""Bounded session framing tests using synthetic frames; no live connection."""
import unittest
from time import monotonic
from test_native_runtime import CODEC, Stream, checksum, NORMAL, frame
from _heliotherm_polling_test.native_write_transport import BoundedNativeExchange, BoundedNativeSession


def ack(body='OK', header=NORMAL):
    payload = ('~'+body+';\r\n').encode('ascii')
    return header+bytes([len(payload)])+payload+bytes([checksum(header,len(payload),payload)])


class SessionTests(unittest.TestCase):
    def test_login_read_logout(self):
        wire = Stream([ack(),frame(),ack()])
        session = BoundedNativeExchange(wire,CODEC)
        deadline = monotonic()+5
        session.session_command('LIN',deadline=deadline)
        self.assertEqual(session.exchange(69,deadline=deadline).value,20)
        session.session_command('LOUT',deadline=deadline)
        session.close()
        self.assertEqual(wire.sent,[b'LIN',b'SP,NR=69',b'LOUT'])
        self.assertTrue(wire.closed)

    def test_bad_ack_quarantines(self):
        for body in ('ERR','OK unexpected','OK,extra',''):
            with self.subTest(body=body):
                wire=Stream([ack(body)])
                session=BoundedNativeExchange(wire,CODEC)
                with self.assertRaises(ValueError):
                    session.session_command('LIN',deadline=monotonic()+5)
                self.assertTrue(wire.closed)
                with self.assertRaises(IOError):
                    session.session_command('LIN',deadline=monotonic()+5)
                self.assertEqual(wire.sent,[b'LIN'])

    def test_short_login_no_retry(self):
        wire=Stream([ack()],short_at=1)
        session=BoundedNativeExchange(wire,CODEC)
        with self.assertRaises(IOError):session.session_command('LIN',deadline=monotonic()+5)
        self.assertEqual(wire.sent,[b'LIN'])
        self.assertTrue(wire.closed)

    def test_logout_failure_visible(self):
        wire=Stream([ack(),ack('ERR')]); session=BoundedNativeExchange(wire,CODEC)
        deadline=monotonic()+5
        session.session_command('LIN',deadline=deadline)
        with self.assertRaises(ValueError):session.session_command('LOUT',deadline=deadline)
        self.assertTrue(session.closed)

    def test_weak_ack_rejected(self):
        wire=Stream([ack(header=bytes.fromhex('02 fd e0 d0 04 00'))])
        session=BoundedNativeExchange(wire,CODEC)
        with self.assertRaises(ValueError):session.session_command('LIN',deadline=monotonic()+5)
        self.assertTrue(session.closed)

    def test_expired_deadline_no_send(self):
        wire=Stream([ack()]);session=BoundedNativeExchange(wire,CODEC)
        with self.assertRaises(TimeoutError):session.session_command('LIN',deadline=monotonic()-1)
        self.assertEqual(wire.sent,[])

    def test_unsupported_command_no_send(self):
        wire=Stream();session=BoundedNativeExchange(wire,CODEC)
        with self.assertRaises(ValueError):session.session_command('OTHER',deadline=monotonic()+5)
        self.assertEqual(wire.sent,[])

    def test_corrupt_ack(self):
        raw=ack();wire=Stream([raw[:-1]+bytes([raw[-1]^1])]);session=BoundedNativeExchange(wire,CODEC)
        with self.assertRaises(ValueError):session.session_command('LIN',deadline=monotonic()+5)
        self.assertTrue(session.closed)

    def test_guarded_lifecycle(self):
        wire=Stream([ack(),frame(),ack()])
        session=BoundedNativeSession(BoundedNativeExchange(wire,CODEC),monotonic()+5)
        with self.assertRaises(RuntimeError):session.exchange(69)
        session.login()
        with self.assertRaises(RuntimeError):session.login()
        self.assertEqual(session.exchange(69).value,20)
        session.finish()
        with self.assertRaises(RuntimeError):session.exchange(69)
        with self.assertRaises(RuntimeError):session.login()
        self.assertEqual(wire.sent,[b'LIN',b'SP,NR=69',b'LOUT'])
        self.assertTrue(wire.closed)

    def test_guard_failed_login(self):
        wire=Stream([ack('ERR'),frame()])
        session=BoundedNativeSession(BoundedNativeExchange(wire,CODEC),monotonic()+5)
        with self.assertRaises(ValueError):session.login()
        with self.assertRaises(RuntimeError):session.exchange(69)
        with self.assertRaises(RuntimeError):session.login()
        self.assertEqual(wire.sent,[b'LIN'])

    def test_guard_failed_logout(self):
        wire=Stream([ack(),ack('ERR')])
        session=BoundedNativeSession(BoundedNativeExchange(wire,CODEC),monotonic()+5)
        session.login()
        with self.assertRaises(ValueError):session.finish()
        with self.assertRaises(RuntimeError):session.finish()
        self.assertTrue(wire.closed)
        self.assertEqual(wire.sent,[b'LIN',b'LOUT'])

    def test_guard_abort_no_logout(self):
        wire=Stream([ack(),frame()])
        session=BoundedNativeSession(BoundedNativeExchange(wire,CODEC),monotonic()+5)
        session.login();session.close();session.close()
        with self.assertRaises(RuntimeError):session.finish()
        self.assertEqual(wire.sent,[b'LIN'])
        self.assertTrue(wire.closed)

if __name__=='__main__':unittest.main(verbosity=2)
