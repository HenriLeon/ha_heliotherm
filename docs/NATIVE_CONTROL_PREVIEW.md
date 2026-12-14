# Dev.4 sprint 6G.2 + 6H — native control previews and staged configuration

> Historical checkpoint: see [Sprint 2B.2 runtime completion](NATIVE_RUNTIME_COMPLETION.md) for the updated implementation and remaining acceptance gates.

**No physical native write capability.** `APPROVED_WRITES` remains empty and
`authorize_write()` always raises. No simulator is imported by HA runtime.
Do not deploy this sprint on the operational dev.3 installation.

## User interface and configuration

The existing native options form gains a preview switch (off by default) and
three independently staged customer candidates (off by default). Staging is
not a whitelist approval. Installation bounds are explicit decimal strings
using a decimal point, with no default operating limits. Both bounds are
required if staged and must respect manufacturer bounds and increments. An
unstaged candidate may retain two valid bounds, or have both fields blank;
it is never selected merely because bounds exist.

| Address | Meaning | Manufacturer range | Increment |
|---|---|---|---|
| SP 69 | Heating circuit room target | 10–25 °C | 0.1 °C |
| SP 71 | Heating circuit warm-up offset | 1–10 K | 1 K |
| SP 72 | Heating circuit setback offset | −10 to −1 K | 1 K |

SP 83 and all other addresses remain outside the preview. Neither switching
on previews nor staging a parameter authorizes any controller modification.

The native number platform is forwarded consistently on setup and unload;
when previews are off it creates no entities. This avoids changing the list
of loaded platforms when options are updated. Modbus platform routing and
original Modbus number code remain unchanged (the original fingerprint is
checked after removing the isolated native-only setup branch).

When previews are on, three number entities are registered disabled by
default and always unavailable, even when enabled manually. Their metadata
shows the staged installation bounds or, for unstaged candidates, the
manufacturer bounds. The latter are descriptive, not operating permission.
They subscribe only to existing catalogue addresses when enabled and expose
valid observed values as attributes; no optimistic value or write callback
is used. Every direct setter call raises HomeAssistantError.

The optional native write authorisation diagnostic reports `disabled` with
staged addresses, empty approved addresses, configuration validity, and
`not_connected` journal health. Journal counters and reconciliation status
remain unknown until the real journal is integrated, rather than inventing
zero or implying a healthy journal. Malformed persisted configuration creates
no control previews and reports invalid configuration. Existing monitoring
is independent of staging validation.

## Acceptance

Run `tools/run_offline_tests.py`, `tools/test_native_framing.py` (requires the
installed htheatpump 1.3.2) and `tools/build_release_candidate.py --tag
v1.0.44-dev.3`. The standard suite includes 20 new tests for configuration,
actual entity methods with HA stubs, and options-flow orchestration. The
options tests execute the actual method with minimal stubs; they do not
validate the real HA form renderer, voluptuous schema behaviour, registry,
setup/reload lifecycle or actual HA service dispatch. Live HA acceptance is
reserved for the later read-only deployment milestone.

Remaining production tasks: authenticated explicit write approval, actual
bounded native transport, durable device-bound journal and reconciliation,
HA worker lifecycle, cross-entry ownership and physical hardware acceptance.
Do not use these previews to attempt physical writes.
