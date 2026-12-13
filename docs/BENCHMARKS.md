# Native TCP benchmarking and performance tuning

## Scope and safety

The standalone benchmark reads parameters through the native Heliotherm protocol over a transparent serial-to-TCP gateway. It is not a Modbus benchmark. It does not write heat pump parameters. Stop all competing clients (including Home Assistant polling, Brainhack and serial diagnostic tools) before starting; restore normal monitoring after testing. Do not expose the gateway to the public Internet.

## Reference installation (12 December 2026)

- Heat pump: Brötje BSW NEO 12, Heliotherm DI 3.1.5 controller.
- Gateway: Waveshare RS232/485/422 TO POE ETH, transparent TCP server, port 502.
- Windows: Python 3.13, standalone virtual environment.
- Linux: Synology DS918+ hosted Home Assistant OS VM, Studio Code Server add-on container, x86_64, Python 3.13.5. This is **not** a Home Assistant Core benchmark.
- Both environments: htheatpump 1.3.2 and pyserial 3.5.
- Benchmark source baseline: `bdcf0ab39f4ed85ee5f1cd50651387071d6a5a54`.

## Reproduction

Clone the repository and select the `native-tcp-dev3` branch (or the corresponding release containing the tools). Run from the repository root in an isolated Python environment. Replace `GATEWAY_HOST` with your own gateway address. The current tools use port 502 and a five-second communication timeout. The fixed workload and exact controller names were validated on DI 3.1.5; other firmware may reject an address or name. Do not interpret that alone as a transport failure.

Windows PowerShell:

```powershell
python -m venv .venv
& .\.venv\Scripts\python.exe -m pip install htheatpump==1.3.2 pyserial==3.5
& .\.venv\Scripts\python.exe tools/test_native_addresses.py GATEWAY_HOST
& .\.venv\Scripts\python.exe tools/benchmark_native_addresses.py GATEWAY_HOST --delay-ms 200 --rounds 3
```

Linux shell (use a development directory outside `custom_components`):

```bash
python3 -m venv .venv
.venv/bin/python -m pip install htheatpump==1.3.2 pyserial==3.5
.venv/bin/python tools/test_native_addresses.py GATEWAY_HOST
.venv/bin/python tools/benchmark_native_addresses.py GATEWAY_HOST --delay-ms 200 --rounds 3
```

After a successful run, repeat with 100, 50, 25 and optionally 0 ms. Stop on errors and investigate before reducing the delay. The smoke test expects MP114 to be invalid on the reference controller; this expectation is firmware-specific. It prints live values, so review output before sharing.

## Method

The benchmark uses a fixed set of 100 distinct addresses (51 MP and 49 SP), with exact expected names from the catalogue. Each round establishes a fresh connection, logs in, reads sequentially, applies the requested delay after each read (including the last), logs out and closes the connection. Measured elapsed time includes session overhead. Rounds are approximately 60 seconds apart, with at least five seconds idle between sessions. Three rounds were performed at each delay on each platform. A zero delay does not mean parallel requests. Unexpected response errors abort the session; invalid or missing addresses cause the benchmark to stop. Cleanup failures are logged separately by the reader and are not independently counted by the benchmark summary.

## Measured results

Initial smoke test: Windows 10/10 in 2.97 s; Linux 10/10 in 2.95 s, including invalid-index handling.

All durations in seconds. Load is maximum observed round duration divided by 60 seconds. Percentage difference compares median Linux duration with median Windows duration.

| Delay (ms) | Platform | Round 1 | Round 2 | Round 3 | Median | Worst load | Valid reads |
|---:|---|---:|---:|---:|---:|---:|---:|
| 200 | Windows | 25.223 | 25.163 | 25.205 | 25.205 | 42.0% | 300/300 |
| 200 | Linux | 25.298 | 25.276 | 25.283 | 25.283 | 42.2% | 300/300 |
| 100 | Windows | 15.222 | 15.199 | 15.165 | 15.199 | 25.4% | 300/300 |
| 100 | Linux | 15.410 | 15.316 | 15.296 | 15.316 | 25.7% | 300/300 |
| 50 | Windows | 10.164 | 10.149 | 10.172 | 10.164 | 17.0% | 300/300 |
| 50 | Linux | 10.379 | 10.303 | 10.321 | 10.321 | 17.3% | 300/300 |
| 25 | Windows | 7.682 | 7.640 | 7.663 | 7.663 | 12.8% | 300/300 |
| 25 | Linux | 7.813 | 7.772 | 7.869 | 7.813 | 13.1% | 300/300 |
| 0 | Windows | 5.132 | 5.123 | 5.152 | 5.132 | 8.6% | 300/300 |
| 0 | Linux | 5.243 | 5.237 | 5.214 | 5.237 | 8.7% | 300/300 |

| Delay (ms) | Linux median difference |
|---:|---:|
| 200 | +0.31% |
| 100 | +0.77% |
| 50 | +1.54% |
| 25 | +1.96% |
| 0 | +2.05% |

Total: 30 successful exclusive-access benchmark sessions, 3,000/3,000 valid reads. An earlier attempt with simultaneous Home Assistant polling failed and is excluded from these controlled results. Exclusive access is a requirement, not merely a performance recommendation.

## Interpretation and proposed configuration

At zero delay, median throughput was approximately 19.5 reads/s on Windows and 19.1 reads/s on Linux. On this installation the host platform difference was small; the tests do not isolate controller, gateway, serial link or network overhead. These results do not establish long-term reliability or performance on other controllers.

Proposed native dev.3 defaults (not implemented at this baseline): polling interval 60 s, inter-request delay 50 ms, communication timeout 5 s, and a consecutive-error threshold of 3 where continuing is protocol-safe. A mismatched response or transport desynchronisation should abort the current session immediately. Never overlap sessions. Report polling duration and utilisation; warn on sustained utilisation above 70%. Configurable settings should accommodate different workloads and host hardware. Do not adopt zero delay as the default based on these short tests alone.

At 50 ms, the Linux reference workload took 10.321 s median for 100 parameters. Extrapolating to all 576 discovered addresses would nearly consume a 60-second interval, even before retries; this is not a measured full-catalogue result or a recommended workload. Poll only applicable, explicitly supported parameters. The pairing-code address SP415 must never be polled or exposed by the integration.

## Remaining validation

- Actual Home Assistant Core performance and lifecycle behaviour.
- Sustained polling, larger selected workloads, reconnects and timeout recovery.
- Different controller firmware, heat pump models, serial gateways and host hardware.
- Modbus regression testing (separate from native benchmarking).

## Community benchmark report template

```text
Integration commit/release:
Heat pump model and firmware:
Gateway model and mode:
Host hardware and operating system:
Execution environment (standalone/add-on/Core):
Python and dependency versions:
Exclusive access confirmed:
Workload size and tool version:
Delay / rounds:
Round durations / median / maximum:
Valid reads / errors / cleanup warnings:
Other observations:
```

Remove private IP addresses, credentials, pairing codes and unnecessary live parameter values before publishing reports.

## Home Assistant Core validation (13 December 2026)

Earlier operational dev.3, commit `acd0585`, reference workload 173 addresses.

| Interval | Delay | Last complete cycle | Utilisation | Valid |
| --- | --- | --- | --- | --- | --- |
| 60 s | 50 ms | 16.787 s | 27.978% | 173/173 |
| 30 s | 50 ms | 16.739 s | 55.797% | 173/173 |
| 30 s | 25 ms | 12.418 s | 41.392% | 173/173 |
| 30 s | 0 ms | 7.969 s | 26.562% | 173/173 |

Ethernet failure 0/173, 13.572 s; recovery 173/173, 8.099 s. RS232 failure 0/173, 14.960 s; recovery 173/173, 7.921 s. Both recovered without reload, with retained failure counts and zero skipped cycles. Reload and Core restart restored 173/173. Intermediate stability checkpoint: 154 successful cycles, no failed/partial/skipped cycles, mean 7.979 s, maximum 9.777 s. Full three-hour test and combined candidate live validation remain pending. These are individual observed cycle durations, not controlled multi-round averages. Conservative defaults remain 60 s/50 ms/5 s.
