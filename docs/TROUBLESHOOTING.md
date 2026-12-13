# Troubleshooting

| Symptom | Checks |
| --- | --- |
| No readings | Verify protocol, gateway mode, host/port, serial wiring/settings, power and exclusive client access. |
| Wrong response type or address | Stop competing clients; inspect logs and firmware compatibility. Do not retry blindly. |
| Partial cycle | Inspect unsupported addresses and conversion failures in polling status attributes. A readable address may have incompatible semantics. |
| Zero readings | Check operating state and equipment applicability; zero alone is not proof of missing hardware. |
| Optional entity missing | Check disabled entities and generated parameter reference. Some addresses are deliberately not exposed. |
| High utilisation or skipped cycles | Increase polling interval, reduce optional workload, investigate timeout and communication errors. |
| Counter 999999 | Possible saturation; raw value retained. |
| Energy statistics warning | Check unit/state class and counter history; avoid duplicate totals and do not reset controller counters. |

For recovery tests disconnect only safely accessible communication cables, never power or safety controls on the heat pump. Reconnect and verify recovery without reload. If a failure persists, capture sanitised logs before restarting. Never share access tokens, credentials, private discovery exports or pairing values.
