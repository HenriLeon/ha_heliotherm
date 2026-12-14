"""Synthetic offline firmware compatibility tests; no controller I/O."""
from time import monotonic
import unittest

from test_native_runtime import CODEC, Stream, checksum, session_ack
from _heliotherm_polling_test.native_write_transport import (
    NORMAL, BoundedNativeExchange, BoundedNativeSession)


BODY = 'SP,NR=9,ID=9,NAME=3.1.5,LEN=4,TP=0,BIT=0,VAL=0,MAX=0,MIN=0,WR=0,US=1'


def firmware_frame(body=BODY, header=NORMAL):
    payload = ('~' + body + ';\r\n').encode('ascii')
    return header + bytes([len(payload)]) + payload + bytes([checksum(header, len(payload), payload)])


class FirmwareTests(unittest.TestCase):
    def test_exact_read_only_request(self):
        self.assertEqual(CODEC.firmware_request(), b'SP,NR=9')
        for value in (None, 0, 1):
            with self.assertRaises(ValueError):
                CODEC.request(9, value)

    def test_compatible_metadata(self):
        self.assertEqual(CODEC.firmware_response(firmware_frame()), '3.1.5')
        # VAL is syntactically checked but does not establish physical identity.
        self.assertEqual(CODEC.firmware_response(firmware_frame(BODY.replace('VAL=0', 'VAL=123'))), '3.1.5')

    def test_incompatible_metadata(self):
        for old, new in [('NR=9','NR=8'), ('ID=9','ID=8'), ('NAME=3.1.5','NAME=3.1.6'),
                         ('LEN=4','LEN=1'), ('TP=0','TP=1'), ('BIT=0','BIT=1'),
                         ('MIN=0','MIN=-1'), ('MAX=0','MAX=1'), ('WR=0','WR=1'),
                         ('US=1','US=0'), ('US=1','US=1,US=1'), (',US=1',''),
                         ('VAL=0','VAL=NaN'), ('VAL=0','VAL=1.5'),
                         ('VAL=0','VAL=12345678901')]:
            with self.subTest(old=old, new=new), self.assertRaises(ValueError):
                CODEC.firmware_response(firmware_frame(BODY.replace(old,new)))

    def test_weak_and_corrupt_frames(self):
        frame = firmware_frame()
        for bad in (frame[:-1], frame[:-1] + bytes([frame[-1] ^ 1]),
                    firmware_frame(header=bytes.fromhex('02 fd e0 d0 04 00'))):
            with self.assertRaises(ValueError):
                CODEC.firmware_response(bad)

    def test_session_read_only_lifecycle(self):
        wire = Stream([session_ack(), firmware_frame(), session_ack()])
        session = BoundedNativeSession(BoundedNativeExchange(wire,CODEC),monotonic()+5)
        with self.assertRaises(RuntimeError):
            session.firmware()
        session.login()
        self.assertEqual(session.firmware(), '3.1.5')
        session.finish()
        self.assertEqual(wire.sent,[b'LIN', b'SP,NR=9', b'LOUT'])
        self.assertTrue(wire.closed)
        with self.assertRaises(RuntimeError):
            session.firmware()

    def test_bad_firmware_closes_without_retry(self):
        wire = Stream([session_ack(), firmware_frame(BODY.replace('3.1.5','3.1.6'))])
        session = BoundedNativeSession(BoundedNativeExchange(wire,CODEC),monotonic()+5)
        session.login()
        with self.assertRaises(ValueError):
            session.firmware()
        self.assertTrue(wire.closed)
        with self.assertRaises(RuntimeError):
            session.firmware()
        self.assertEqual(wire.sent,[b'LIN', b'SP,NR=9'])


if __name__ == '__main__':
    unittest.main(verbosity=2)
