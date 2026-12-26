# Sprint 12 · Read-only background catalogue

For native TCP only, enable **Read all 575 parameters in the background (read-only)** in Configure. Saving reloads the entry. Existing sensor subscriptions keep their cadence. The additional diagnostic channel reads the complement of the active set. It does not change write authorisation, customer limits, the Modbus path or the controller configuration.

With 180 regular values and a 30-second interval at a small inter-request delay, 395 additional addresses rotate through five batches of at most 80. The effective sweep depends on configured delays, active subscriptions, communication time and customer requests. A slow regular poll (over 60% of the interval), unsuccessful poll or busy communication slot defers the batch. No simultaneous sessions are started. A failed batch drops its affected readings and cannot make the main readings disappear. Old readings expire after a sweep plus two intervals. Measurements across batches are not simultaneous.

Existing disabled entities remain disabled. Separate read-only sensors present those values and the previously catalogue-only points. They do not participate in write verification. Turning the option off stops the slow channel on reload. The original catalogue CSV describes the ordinary channels. Background readings with uncertain semantics retain provisional labels. Do not treat zero on inactive equipment as proof of installation.

The new menu module is generated with `python tools/build_menu_preview.py`. Use a new versioned resource URL, as described in MENU_CARD.md. Purple highlights documented **Fachmannebene** paths. Provisional restricted classifications have a separate label. Neither grants write access. The sensitive pairing address is excluded, and even reset-related parameter codes are only read by address.

## Observation

Start the 20–24-hour clock after a complete sweep with 575 distinct available addresses in MP · SP. Check the native operational review and record the runtime start, regular counts, background target, fresh, complete_sweeps, last_full_sweep, failed_batches, partial_batches, deferred, max_batch_seconds and any missing codes. Recheck after the observation with the same runtime start. A reload or restart resets these counters. Verify journal state and compare any intervening customer changes with operator records. No routine controller writes are needed.
