# Step 6D.4 — installed library framing probe

Run `python tools/test_native_framing.py` separately using the environment with htheatpump 1.3.2 installed. No real controller instance, serial port or network socket is created. Only read commands are constructed, and all bytes remain in memory. The suite deliberately is not added to the dependency-free regression runner.

The nine tests exercise the real library methods, including weak checksum acceptance and ignored short write counts. Fixtures are generated with the library's own checksum routines; this is a consistency test, not independent validation against recorded wire bytes. A finite simulated read budget demonstrates a possible guard, not a real elapsed-time deadline. No claim is made that real blocking serial operations are bounded. The next implementation must enforce actual deadlines, short-write detection, stale-response isolation and shared locking. No write permission is granted.

The development container lacks htheatpump, so these tests require Windows execution before acceptance. Existing 92-test regression suite remains separate.
