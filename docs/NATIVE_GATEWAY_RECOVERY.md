# Native TCP gateway recovery

The offline tests use an in-memory heat pump, Home Assistant stubs and the production polling engine. No network connection or controller intervention is required.

## What changed

After a foreground failure the hub was unavailable, but its background cache still contained recent samples. A quick reconnect could make an old sample available before its next scheduled read. The regression test reproduced this with the last point in a 395-point background sweep.

The hub now drops background values and freshness timestamps before notifying subscribers of an outage. It keeps the position in the sweep so repeated interruptions still allow later batches to run. The first successful poll restores the foreground readings. Background readings return batch by batch. A skipped poll alone does not clear a healthy cache.

## Reproduce from the repository root

Run the standard suite, then the two optional suites with htheatpump 1.3.2 installed.

```text
python tools/run_offline_tests.py
python tools/test_native_framing.py
python tools/test_native_runtime_framing.py
```

| Simulated event | Verified outcome |
|---|---|
| Mid-poll connection reset, connection refusal and login timeout | The valid prefix is discarded. Power and COP become unavailable. The last success timestamp stays unchanged. |
| New session after three failures | Fresh power and COP replace the previous readings. The failure streak returns to zero and the maximum remains three. |
| Outage between or during background sweeps | Old readings stay unavailable until read again. An interrupted sweep with missing points cannot count as complete. |
| Cancellation and shutdown | Shutdown waits for the worker. Further refresh requests do not open sessions. |
| Truncated or fragmented replies and consecutive buffered frames | The bounded exchange closes a truncated stream, refuses late data on it and consumes one complete frame at a time on a new stream. |

The bounded exchange and the ordinary polling client use different transports. In-memory tests cannot establish whether a physical gateway retains serial bytes across TCP connections. Verify that separately before cutover. A complete delayed reply for the same address arriving on a new connection may be indistinguishable from a current reply.
