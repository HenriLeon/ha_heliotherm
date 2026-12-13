"""Opt-in offline tests against installed htheatpump 1.3.2; no real transport."""
from importlib.metadata import version
import unittest
from htheatpump import HtHeatpump

NORMAL = bytes.fromhex('02 fd e0 d0 00 00')
WEAK = bytes.fromhex('02 fd e0 d0 04 00')
BODY = 'SP,NR=69,ID=69,NAME=HKR Soll_Raum,LEN=4,TP=1,BIT=1,VAL=20.0,MAX=25.0,MIN=10.0,WR=1,US=1'
GLOBALS = HtHeatpump.read_response.__globals__

class MemorySerial:
    def __init__(self, data=b'', *, budget=263, short=False):
        self.data = data
        self.budget = budget
        self.writes = []
        self.short = short
    def read(self, size):
        if size > self.budget:
            raise TimeoutError('Simulated read budget exhausted')
        self.budget -= size
        result, self.data = self.data[:size], self.data[size:]
        return result
    def write(self, data):
        self.writes.append(data)
        return len(data)-1 if self.short else len(data)

class OfflineClient:
    # Bind actual methods without instantiating the real controller class.
    read_response = HtHeatpump.read_response
    send_request = HtHeatpump.send_request
    def __init__(self, serial):
        if type(serial) is not MemorySerial:
            raise TypeError('Memory transport only')
        self._ser = serial

def frame(body=BODY, header=NORMAL):
    payload = ('~'+body+';\r\n').encode('ascii')
    rules = GLOBALS['RESPONSE_HEADER'][header]
    corrected = rules['payload_len'](len(payload))
    checksum = rules['checksum'](header, corrected, payload)
    return header + bytes([len(payload)]) + payload + bytes([checksum])

class FramingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if version('htheatpump') != '1.3.2':
            raise RuntimeError('Expected exactly htheatpump 1.3.2')
    def test_normal_frame(self):
        self.assertEqual(OfflineClient(MemorySerial(frame())).read_response(), BODY)
    def test_corrupted_checksum(self):
        f = frame()
        with self.assertRaises(IOError):
            OfflineClient(MemorySerial(f[:-1]+bytes([f[-1]^1]))).read_response()
    def test_truncated_frame(self):
        with self.assertRaises(IOError):
            OfflineClient(MemorySerial(frame()[:-1])).read_response()
    def test_unknown_header(self):
        with self.assertRaises(IOError):
            OfflineClient(MemorySerial(b'xxxxxx'+frame()[6:])).read_response()
    def test_weak_checksum(self):
        f = frame(header=WEAK)
        self.assertEqual(f[-1], 0)
        self.assertEqual(OfflineClient(MemorySerial(f)).read_response(), BODY)
        changed = f.replace(b'VAL=20.0', b'VAL=21.0')
        self.assertIn('VAL=21.0', OfflineClient(MemorySerial(changed)).read_response())
    def test_zero_length_bounded_by_fixture(self):
        with self.assertRaises(TimeoutError):
            OfflineClient(MemorySerial(NORMAL+b'\0'+b'x'*300)).read_response()
    def test_single_request(self):
        serial = MemorySerial()
        OfflineClient(serial).send_request('SP,NR=69')
        self.assertEqual(serial.writes, [HtHeatpump.send_request.__globals__['create_request']('SP,NR=69')])
    def test_short_write_library_limitation(self):
        serial = MemorySerial(short=True)
        self.assertIsNone(OfflineClient(serial).send_request('SP,NR=69'))
        self.assertEqual(len(serial.writes), 1)
    def test_no_real_transport(self):
        with self.assertRaises(TypeError):
            OfflineClient(object())

if __name__ == '__main__':
    unittest.main(verbosity=2)
