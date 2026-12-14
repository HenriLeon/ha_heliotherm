# Dev.4 Sprint 2B.2 — integrated runtime foundation (offline acceptance)

Baseline: Git archive `3a597e358dc77e665b5337069aae2ee97fffad34`,
Sprint 2B.1, integration ZIP SHA-256
`715054e85e73829ff8a9c31ac82443ce356077b819faee1e681c9682f262ef4b`.
This document supersedes the implementation status in the earlier sprint
notes. Those notes describe historical checkpoints, not current live capability.

## HA options defect

The actual HA frontend rejected six required blank installation-bound strings.
The fields now use optional schema markers with suggested values rather than
required markers or persistent defaults. A missing limit in a submitted form
is explicitly treated as an empty string (including when clearing old limits).
Both valid limits are still required for a staged candidate. A partially filled
unstaged pair remains invalid. Staging and preview selection still never grant
permission. Stub tests check optional markers, missing/empty values and old
value clearing. Actual voluptuous/HA frontend behaviour must be accepted
separately. Existing Modbus options remain unchanged.

## Session, worker and journal

The existing internal transaction core now owns the engine lock from before
reservation through bounded connect (if supplied by caller), LIN, pre-read,
single write, readback, LOUT and durable completion. It uses a single-use
BoundedNativeSession with one 15-second monotonic I/O deadline. A numeric-IP
connector is provided but not bound to HA. It makes one socket connection
attempt, rejects hostnames/scoped IPv6 and never retries. Unverified/weak
headers, corrupt replies and short sends close the stream. A failed logout
after a possible write is uncertain, even after matching readback. A failure
before any attempted write is rejected. No automatic retry or rollback.

RuntimeWorker runs one operation at a time in HA's executor interface, with
a 5-second default start deadline and shielded completion. Caller cancellation
cannot release the engine lock early. Shutdown waits for ongoing work; a
failed operation is not allowed to clear unresolved persistent state. I/O
deadlines do not bound SQLite commits, OS scheduling or an arbitrary injected
factory/stream. Diagnostic snapshots remain separate read-only executor jobs.

The runtime has internal administrator-only provisioning and reconciliation
methods. They require a trusted HA Context user ID, active administrator lookup
and explicit boolean confirmation. No HA service, button or config-flow action
is registered. Do not call these methods manually against an operational device.
Normal HA setup supplies neither an engine nor a write/reconciliation session
factory to the runtime. Only offline tests inject these dependencies.

Provisioning is explicit and exclusive: write/fsync an O_EXCL marker first,
then create a new database without overwriting an existing file. An interrupted
attempt, or deletion of the database while the marker survives, blocks recreation.
The marker is not a tamper-proof external monotonic record. Journal schema 2
records the provisioning actor and UTC time. Schema 1 is deliberately rejected;
there is no automatic migration, deletion, or reset. No operational journal
has been provisioned in the known baseline. Do not create one for this test.

Reconciliation reviews the current unresolved token and candidate, acquires the
same communication lock, verifies that the token is still current, opens a new
read-only session, compares strong readback to the explicitly reviewed value,
and requires valid logout. Clearing the block and appending the reconciliation
audit record (actor, reviewed/observed value and UTC time) are atomic. Mismatch,
stale token, invalid response, logout/commit failure or missing storage leaves
state blocked. The old outcome and counters remain historical; reconciliation
never retroactively confirms a write. Rejected maintenance attempts are not
persisted in this version. Tests exercise authenticated admin lookup with stubs.
Live reconciliation remains disabled because controller identity and remote
buffer freshness have not yet been established.

## Acceptance and remaining gates

Run the standard suite, both library-dependent framing suites, and local
candidate builder. All newly integrated transaction and admin workflows use
synthetic memory streams and HA stubs; the connector test uses only IPv4
loopback and the existing exchange tests use socketpairs. The two new actual
library framing tests build synthetic acknowledgements with the installed
1.3.2 checksum rules; they do not capture real gateway responses.

Before any physical write: verify actual physical controller identity,
endpoint exclusivity across HA entries and other clients, real LIN/LOUT
headers and acknowledgement compatibility, gateway stale-response behaviour,
HA service authorization and direct human confirmation, provisioning/review
UI, backup-rollback policy, and the real bounded session factory. The public
HA setter is still unconditionally denied, approved whitelist empty, and
physical write transport disconnected. The monitoring path is unchanged.

Keep the operational 24-hour test installation frozen. This package is for
Windows development acceptance only, not a deployment or public release.
