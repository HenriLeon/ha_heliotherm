"""Run each offline suite in its own process to isolate test stubs."""
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
COMMANDS = (
    ("test_native_polling.py",),
    ("test_native_hub.py",),
    ("test_native_circulation.py",),
    ("test_native_weekly.py",),
    ("test_native_schedules.py",),
    ("test_native_background.py",),
    ("test_native_efficiency.py",),
    ("test_parameter_reference.py",),
    ("test_modbus_regression.py",),
    ("test_release_candidate.py",),
    ("test_native_write_policy.py",),
    ("test_native_write_transaction.py",),
    ("test_native_protocol.py",),
    ("test_native_session_lock.py",),
    ("test_native_worker.py",),
    ("test_native_bounded_transport.py",),
    ("test_native_journal.py",),
    ("test_native_audit.py",),
    ("test_native_write_diagnostics.py",),
    ("test_native_service.py",),
    ("test_native_control_preview.py",),
    ("test_native_runtime.py",),
    ("test_native_session_runtime.py",),
    ("test_native_runtime_completion.py",),
    ("test_native_admin_services.py",),
    ("test_native_marker.py",),
    ("test_native_firmware.py",),
    ("test_native_extended_trials.py",),
    ("test_poll_continuity.py",),
    ("generate_parameter_reference.py", "--check"),
)

def main():
    for script, *args in COMMANDS:
        print(f"=== {script} ===", flush=True)
        subprocess.run([sys.executable, str(ROOT / "tools" / script), *args], cwd=ROOT, check=True)
    print("All offline suites and reference check passed.")

if __name__ == "__main__":
    main()
