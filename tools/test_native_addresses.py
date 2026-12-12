"""Standalone live smoke test; stop Home Assistant native polling first."""
import importlib.util
import json
import sys
import time
from pathlib import Path

PACKAGE = Path(__file__).resolve().parents[1] / "custom_components" / "ha_heliotherm"


def load_module(name, filename):
    """Load a standalone module without changing Python's search path."""
    spec = importlib.util.spec_from_file_location(name, PACKAGE / filename)
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load {filename}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


NativeTcpHeatpump = load_module(
    "_heliotherm_dev_native_client", "native_client.py"
).NativeTcpHeatpump
read_addresses = load_module(
    "_heliotherm_dev_native_address_reader", "native_address_reader.py"
).read_addresses

def main():
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python tools/test_native_addresses.py HOST")
    catalogue = json.loads((PACKAGE / "parameter_catalogue.json").read_text(encoding="utf-8"))
    index = {(p["type"], p["number"]): p for p in catalogue["parameters"]}
    selected = [("MP", 5), ("MP", 63), ("MP", 65), ("MP", 66),
                ("MP", 90), ("MP", 106), ("SP", 80), ("SP", 209), ("SP", 360)]
    requests = [(kind, number, index[kind, number]["controller_name"])
                for kind, number in selected]
    # One deliberately invalid address, to verify that subsequent reads still work.
    requests.insert(2, ("MP", 114, None))
    hp = NativeTcpHeatpump(f"socket://{sys.argv[1]}:502", timeout=5)
    start = time.monotonic()
    results = read_addresses(hp, requests)
    passed = 0
    for kind, number, name in requests:
        fields = results[kind, number]
        if fields is None:
            ok = (kind, number) == ("MP", 114)
            print(f"{kind} {number:3} | INVALID_INDEX | {'PASS' if ok else 'FAIL'}")
        else:
            ok = (kind, number) != ("MP", 114)
            print(f"{kind} {number:3} | {fields['NAME']:35} | {fields['VAL']:12} | {'PASS' if ok else 'FAIL'}")
        passed += ok
    print(f"Result: {passed}/{len(requests)}; elapsed {time.monotonic()-start:.2f} s")
    if passed != len(requests):
        raise SystemExit(1)

if __name__ == "__main__":
    main()
