import unittest
from simulate_bounded_transport import BoundedFixtureTransport, MemoryStream, QuarantinedError
from simulate_native_protocol import parse_frame
from test_native_protocol import frame


class BoundedTransportTests(unittest.TestCase):
    def exchange(self, t, **kw):
        return t.exchange(b'fixture', validate=lambda f: parse_frame(f, 69), **kw)

    def test_fragmented_frame(self):
        s = MemoryStream([bytes([b]) for b in frame()]); t = BoundedFixtureTransport(s)
        self.assertEqual(self.exchange(t).value, 20)
        self.assertEqual(s.writes, [b'fixture'])

    def test_short_write(self):
        s = MemoryStream([frame()], short=True); t = BoundedFixtureTransport(s)
        with self.assertRaises(IOError): self.exchange(t)
        self.assertTrue(t.quarantined and s.closed)
        self.assertEqual(len(s.writes), 1)

    def test_truncated_frame(self):
        t = BoundedFixtureTransport(MemoryStream([frame()[:-1]]))
        with self.assertRaises(TimeoutError): self.exchange(t)
        self.assertTrue(t.quarantined)

    def test_zero_length_rejected(self):
        t = BoundedFixtureTransport(MemoryStream([frame()[:6]+b'\0'+b'x'*300]))
        with self.assertRaises(ValueError): self.exchange(t)
        self.assertTrue(t.quarantined)

    def test_bad_header(self):
        t = BoundedFixtureTransport(MemoryStream([b'xxxxxx'+frame()[6:]]))
        with self.assertRaises(ValueError): self.exchange(t)
        self.assertTrue(t.quarantined)

    def test_validator_failure(self):
        f = frame(); t = BoundedFixtureTransport(MemoryStream([f[:-1]+bytes([f[-1]^1])]))
        with self.assertRaises(ValueError): self.exchange(t)
        self.assertTrue(t.quarantined)

    def test_deadline_during_fragmentation(self):
        ticks = iter(range(100)); s = MemoryStream([bytes([b]) for b in frame()])
        t = BoundedFixtureTransport(s, clock=lambda: next(ticks))
        with self.assertRaises(TimeoutError): self.exchange(t, timeout=8)
        self.assertTrue(t.quarantined)

    def test_late_response_cannot_be_reused(self):
        s = MemoryStream([TimeoutError('fixture timeout'), frame()]); t = BoundedFixtureTransport(s)
        with self.assertRaises(TimeoutError): self.exchange(t)
        with self.assertRaises(QuarantinedError): self.exchange(t)
        self.assertEqual(len(s.writes), 1)
        self.assertEqual(len(s.chunks), 1)
        with self.assertRaises(TypeError): BoundedFixtureTransport(s)

    def test_read_exception(self):
        t = BoundedFixtureTransport(MemoryStream([OSError('fixture failure')]))
        with self.assertRaises(OSError): self.exchange(t)
        self.assertTrue(t.quarantined)

    def test_invalid_timeout_no_io(self):
        s = MemoryStream(); t = BoundedFixtureTransport(s)
        for timeout in (0, -1, float('nan'), float('inf'), True):
            with self.assertRaises(ValueError): self.exchange(t, timeout=timeout)
        self.assertFalse(s.writes)

    def test_real_transport_rejected(self):
        with self.assertRaises(TypeError): BoundedFixtureTransport(object())

    def test_separate_fixture_generation(self):
        old = BoundedFixtureTransport(MemoryStream())
        with self.assertRaises(TimeoutError): self.exchange(old)
        new = BoundedFixtureTransport(MemoryStream([frame()]))
        self.assertEqual(self.exchange(new).value, 20)
        self.assertTrue(old.quarantined)


if __name__ == '__main__': unittest.main(verbosity=2)
