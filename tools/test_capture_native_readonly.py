"""Capture utility tests against real library framing; no physical connections."""
import unittest
from unittest.mock import patch
from capture_native_readonly import capture, COMMANDS
from test_native_framing import frame, BODY, WEAK
from htheatpump import HtHeatpump

ENCODE = HtHeatpump.send_request.__globals__['create_request']
FIRMWARE = 'SP,NR=9,ID=9,NAME=3.1.5,LEN=4,TP=0,BIT=0,VAL=0,MAX=0,MIN=0,WR=0,US=1'


class MemoryStream:
    def __init__(self, data, short=False):
        self.data = data
        self.sent = []
        self.short = short

    def settimeout(self, seconds):
        assert 0 < seconds <= 15

    def send(self, request):
        self.sent.append(request)
        return len(request) - int(self.short)

    def recv(self, size):
        size = min(size, 3)
        chunk, self.data = self.data[:size], self.data[size:]
        return chunk


class CaptureTests(unittest.TestCase):
    def run_capture(self, wire, records):
        with patch('socket.socket', side_effect=AssertionError('Network forbidden')):
            capture(wire, ENCODE, records.append)

    def test_fixed_read_only_sequence(self):
        wire = MemoryStream(frame('OK') + frame(FIRMWARE) + frame(BODY)
                            + frame(FIRMWARE) + frame('OK'))
        records = []
        self.run_capture(wire, records)
        self.assertEqual(wire.sent, [ENCODE(c) for c in COMMANDS])
        self.assertEqual([r['command'] for r in records], list(COMMANDS))
        self.assertEqual(records[2]['body'], BODY)
        self.assertEqual(records[2]['rx'], frame(BODY).hex())

    def test_wrong_address_aborts(self):
        wire = MemoryStream(frame('OK') + frame(BODY))
        records = []
        with self.assertRaises(ValueError):
            self.run_capture(wire, records)
        self.assertEqual(wire.sent, [ENCODE(c) for c in COMMANDS[:2]])
        self.assertEqual(records[-1]['rx'], frame(BODY).hex())

    def test_weak_header_preserved_and_aborts(self):
        raw = frame('OK', header=WEAK)
        wire = MemoryStream(raw)
        records = []
        with self.assertRaises(ValueError):
            self.run_capture(wire, records)
        self.assertEqual(records[-1]['rx'], raw[:7].hex())
        self.assertEqual(len(wire.sent), 1)

    def test_short_send_no_retry(self):
        wire = MemoryStream(b'', short=True)
        records = []
        with self.assertRaises(IOError):
            self.run_capture(wire, records)
        self.assertEqual(len(wire.sent), 1)

    def test_partial_frame_preserved(self):
        raw = frame('OK')[:-1]
        wire = MemoryStream(raw)
        records = []
        with self.assertRaises(IOError):
            self.run_capture(wire, records)
        self.assertEqual(records[-1]['rx'], raw.hex())

    def test_checksum_failure(self):
        raw = frame('OK')
        raw = raw[:-1] + bytes([raw[-1] ^ 1])
        wire = MemoryStream(raw)
        records = []
        with self.assertRaises(ValueError):
            self.run_capture(wire, records)
        self.assertEqual(records[-1]['rx'], raw.hex())
        self.assertEqual(len(wire.sent), 1)


if __name__ == '__main__':
    unittest.main(verbosity=2)
