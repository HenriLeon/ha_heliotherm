# Contributing (development preview)

Before distributing derivative code, establish the applicable upstream licence and permissions. Preserve original author and contributor attribution. For parameter evidence, provide controller model/firmware, gateway mode, MP/SP address, original parameter name, proposed interpretation, units and source of evidence. Distinguish observed values from manufacturer documentation and hypotheses. Do not publish pairing codes, access tokens, private discovery data, private IPs or credentials. Do not perform experimental writes to determine semantics.

Use a separate development checkout and Python 3.13. Run `python tools/run_offline_tests.py` and regenerate the reference with `python tools/generate_parameter_reference.py` after catalogue changes. Preserve existing entity keys and Modbus behaviour. Report actual hardware test scope and limitations; do not label simulated tests hardware validation. Provide small reproducible changes and tests.
