# Roadmap

- Complete dev.3 stability, combined live validation, licence/attribution review and release packaging checks.
- Fill translation gaps and verify equipment-dependent measurements and counter semantics using documented evidence.
- dev.4 proposal: explicitly enabled customer-level native writes only after parameter-level verification of semantics, permissions, safe bounds and readback. Default read-only. Serialize writes with polling and do not blindly retry.
- dev.5 proposal: specialist controls only with backend-enforced authorization, separate protected unlock if controller authentication is absent, rate limiting, timeout, audit trail and explicit confirmation where appropriate. A HA PIN cannot secure the raw gateway. Protect it at network level.
- Safety-critical, reset, sensitive and unknown parameters remain excluded from remote writes. Protocol writability and catalogue min/max do not establish safe operating limits.

These are proposals, not implemented functionality or a promised release schedule. Original Modbus write behaviour is separate.
