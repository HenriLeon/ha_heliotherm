# Release candidate packaging (development only)

The validation workflow targets pushes to native-tcp-dev4 and native-tcp-alpha-acceptance, pull requests and manual dispatch. It runs offline tests, dashboard checks and packaging on Windows and Ubuntu without publishing. Review actual CI, HACS and hassfest results separately.

Run `python tools/test_release_candidate.py` to exercise temporary installation, full directory replacement and byte-for-byte rollback. Set `HELIOTHERM_PREVIOUS_ZIP` to a trusted prior local archive to replace the synthetic fixture. The test adds an obsolete module to catch accidental overlays. It does not start HA or migrate a real registry.

Run `python tools/run_offline_tests.py`, then `python tools/build_release_candidate.py --tag v1.0.45-dev.1`. The output is `dist/ha_heliotherm.zip` and a SHA-256 digest. The tag argument only checks the manifest version. The ZIP contains integration files at its root, with deterministic timestamps, sorted names and normalized line endings. Repeated builds with the same Python/zlib environment should match. Unexpected files fail validation; cache files are omitted. No bundled manuals, screenshots, discovery exports or development tools enter this ZIP. This is not a content-level privacy audit or a complete redistribution package; add applicable licence notices and review the allowlist after licence clearance.

The provisional HACS minimum is Core 2026.12.2. A manual native upgrade passed on that version. Older Core versions, installation through HACS and brand asset rights remain unverified.

Follow the [release checklist](RELEASE_CHECKLIST.md) before preparing a prerelease. Review the default branch and its workflows separately before merging.

References: https://www.hacs.xyz/docs/publish/start/ ; https://www.hacs.xyz/docs/publish/integration/ ; https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax
