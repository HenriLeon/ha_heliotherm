# Step 6E.3 — Offline bounded transport prototype

The fixture-only guard assembles fragmented response frames using one monotonic
exchange deadline, checks complete transmission, bounds the frame size using the
one-byte length field, rejects zero-length frames and delegates integrity and
identity validation to a mandatory caller-supplied validator. An exchange failure
closes and permanently quarantines that fixture stream. No automatic retry or
reset is provided. A new fixture generation is independent of the old one.

The tests use synthetic checksums from Step 6D.3, not actual native checksums.
The prototype assumes a single caller under the existing exclusive session lock;
it is not wired into the worker or HA. It checks deadlines between fixture calls,
not during real blocking I/O. It cannot prove a physical gateway has discarded
buffered data on reconnect, or distinguish a delayed duplicate response on an
otherwise successful connection. A new physical session must not clear an
uncertain write outcome; persistent reconciliation is a separate requirement.
The deadline here is per exchange; the future transaction adapter must propagate
one overall deadline across all exchanges. No real serial or TCP access exists.

Run `python tools/test_native_bounded_transport.py` or the standard offline suite.
The opt-in actual library framing tests remain separate.
