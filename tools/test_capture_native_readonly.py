"""Capture utility tests against real library framing; no physical connections."""
import unittest
from unittest.mock import patch
from capture_native_readonly import capture, COMMANDS, IDENTITY_COMMANDS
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
    def run_capture(self, wire, records, **kwargs):
        with patch('socket.socket', side_effect=AssertionError('Network forbidden')):
            capture(wire, ENCODE, records.append, **kwargs)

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


    def identity_frame(self, value=1234567):
        return frame(f'SP,NR=3,ID=3,NAME=Liegenschaft,LEN=4,TP=0,BIT=0,VAL={value},MAX=2147483647,MIN=0,WR=1,US=1')

    def test_identity_matches_twice_without_disclosure(self):
        identity = self.identity_frame()
        wire = MemoryStream(frame('OK') + identity + frame(FIRMWARE) + frame(BODY)
                            + frame(FIRMWARE) + identity + frame('OK'))
        records = []
        self.run_capture(wire, records, expected_identity=1234567)
        self.assertEqual(wire.sent, [ENCODE(c) for c in IDENTITY_COMMANDS])
        self.assertEqual(sum(r.get('identity_match') is True for r in records), 2)
        self.assertFalse(any('rx' in r or 'body' in r for r in records))
        self.assertNotIn('1234567', str(records))

    def test_identity_mismatch_aborts_and_redacts(self):
        wire = MemoryStream(frame('OK') + self.identity_frame(7654321))
        records = []
        with self.assertRaises(ValueError):
            self.run_capture(wire, records, expected_identity=1234567)
        self.assertEqual(len(wire.sent), 2)
        self.assertIsNone(records[-1]['rx'])
        self.assertNotIn('7654321', str(records))

    def test_identity_changes_mid_session(self):
        wire = MemoryStream(frame('OK') + self.identity_frame() + frame(FIRMWARE)
                            + frame(BODY) + frame(FIRMWARE) + self.identity_frame(7654321))
        records = []
        with self.assertRaises(ValueError):
            self.run_capture(wire, records, expected_identity=1234567)
        self.assertEqual(len(wire.sent), 6)
        self.assertIsNone(records[-1]['rx'])

    def test_identity_wrong_metadata(self):
        raw = self.identity_frame()
        wire = MemoryStream(frame('OK') + frame('SP,NR=3,ID=3,NAME=Other,LEN=4,TP=0,BIT=0,VAL=1234567,MAX=2147483647,MIN=0,WR=1,US=1'))
        records = []
        with self.assertRaises(ValueError):
            self.run_capture(wire, records, expected_identity=1234567)
        self.assertIsNone(records[-1]['rx'])

    def test_identity_invalid_expected_before_io(self):
        for value in (0, -1, True, 2147483648, '1234567'):
            wire = MemoryStream(b'')
            with self.assertRaises(ValueError):
                self.run_capture(wire, [], expected_identity=value)
            self.assertFalse(wire.sent)

    def test_identity_unexpected_reply_redacted_at_login(self):
        wire = MemoryStream(self.identity_frame())
        records = []
        with self.assertRaises(ValueError):
            self.run_capture(wire, records, expected_identity=1234567)
        self.assertIsNone(records[-1]['rx'])


if __name__ == '__main__':
    unittest.main(verbosity=2)
