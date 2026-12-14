# Sprint 4 — offline reconciliation safeguards

The Sprint 3B operational baseline remains 63c1d0f. Sprint 4 is development
only until separately accepted. Physical writes and live reconciliation are
still disconnected from normal HA setup.

Journal schema 2 and the existing provisioning marker format are retained.
The marker must be present, bounded, parseable and consistent with database
binding, actor and provisioning time. A marker failure blocks diagnostics
and transaction operations; it is never automatically repaired. This is not
a tamper-proof or anti-rollback mechanism.

SP9 is a read-only compatibility probe for the recorded DI 3.1.5 catalogue
profile. The actual physical response framing and VAL representation remain
unverified. The strict normal-header checksum parser rejects unknown
metadata and firmware names. SP9 is not a write candidate.

The internal offline reconciliation path holds the same exclusive engine
lock as before, validates the journal and token, starts a new bounded session,
logs in, reads SP9, reads the target parameter, reads SP9 again and logs out.
All exchanges share the deadline. The reviewed value must match the observed
value; failures preserve the unresolved journal state. No retry or setter
is used. The existing journal audit semantics remain unchanged.

New sessions and checksummed matching metadata do not prove physical device
identity or response freshness: the gateway could retain or replay bytes.
No unique controller identifier, authenticated response or replay protection
has been established. Do not connect this path to a physical controller
until identity, gateway buffering/freshness, endpoint exclusivity, actual
wire framing and operational authorization have been separately validated.
Never fabricate transactions in the production journal.

Acceptance (offline only):
- python tools/run_offline_tests.py
- python tools/test_native_framing.py
- python tools/test_native_runtime_framing.py
- python tools/build_release_candidate.py --output ha_heliotherm.zip

The framing suites require htheatpump 1.3.2 and pyserial 3.5. Synthetic fixtures
are not independent physical captures. No HA deployment or publication is
authorized by passing these tests.
