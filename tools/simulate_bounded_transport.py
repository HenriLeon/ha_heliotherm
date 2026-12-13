"""Offline transport guard. No real serial/socket access or hardware commands."""
from collections import deque
from math import isfinite
from time import monotonic


class QuarantinedError(IOError):
    pass


class MemoryStream:
    """Scripted fragments; a new fixture represents a separate stream generation."""
    def __init__(self, chunks=(), *, short=False):
        self.chunks = deque(chunks)
        self.short = short
        self.writes = []
        self.closed = False

    def write(self, data, timeout):
        self.writes.append(data)
        return len(data) - 1 if self.short else len(data)

    def read(self, size, timeout):
        if not self.chunks:
            return b''
        chunk = self.chunks.popleft()
        if isinstance(chunk, Exception):
            raise chunk
        if len(chunk) > size:
            self.chunks.appendleft(chunk[size:])
        return chunk[:size]

    def close(self):
        self.closed = True


class BoundedFixtureTransport:
    """One exchange at a time; terminal quarantine on any exchange failure.

    Frame envelope only: integrity/identity validation must be supplied by caller.
    No reset/reconnect method; no guarantee about physical gateway buffers.
    """
    def __init__(self, stream, *, clock=monotonic):
        if type(stream) is not MemoryStream or stream.closed:
            raise TypeError('Open memory fixture required')
        self._stream = stream
        self._clock = clock
        self.quarantined = False

    def _remaining(self, deadline):
        remaining = deadline - self._clock()
        if not isfinite(remaining) or remaining <= 0:
            raise TimeoutError('Exchange deadline exceeded')
        return remaining

    def _read_exact(self, size, deadline):
        result = bytearray()
        while len(result) < size:
            chunk = self._stream.read(size - len(result), self._remaining(deadline))
            self._remaining(deadline)
            if not chunk:
                raise TimeoutError('Incomplete response')
            result.extend(chunk)
        return bytes(result)

    def exchange(self, request, *, timeout=5, validate):
        if self.quarantined or self._stream.closed:
            raise QuarantinedError('Stream unusable')
        if not isinstance(request, bytes) or not request or len(request) > 263:
            raise ValueError('Invalid fixture request')
        if isinstance(timeout, bool) or not isfinite(timeout) or not 0 < timeout <= 60:
            raise ValueError('Invalid timeout')
        if not callable(validate):
            raise TypeError('Response validator required')
        deadline = self._clock() + timeout
        try:
            if self._stream.write(request, self._remaining(deadline)) != len(request):
                raise IOError('Short transmission')
            self._remaining(deadline)
            prefix = self._read_exact(7, deadline)
            if prefix[:6] not in {bytes.fromhex('02 fd e0 d0 '+x+' 00') for x in ('00','01','02','04','08')}:
                raise ValueError('Unknown response header')
            size = prefix[6]
            if not size:
                raise ValueError('Zero length response not accepted for write path')
            frame = prefix + self._read_exact(size + 1, deadline)
            result = validate(frame)
            self._remaining(deadline)
            return result
        except BaseException:
            self.quarantined = True
            self._stream.close()
            raise
