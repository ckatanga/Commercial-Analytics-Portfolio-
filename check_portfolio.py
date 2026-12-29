"""Check all three projects and reconcile the electricity workbook to its tables."""
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parent


def main():
    checks = [
        ("Mining economics", ["-m", "unittest", "-v", "test_lab"]),
        ("Agricultural GIS", ["-m", "unittest", "-v", "test_farm"]),
        ("Power dispatch", ["-m", "unittest", "-v", "test_dispatch", "test_risk"]),
        ("Workbook reconciliation", ["audit_run.py"]),
    ]
    for label, command in checks:
        print(f"\nChecking {label}", flush=True)
        subprocess.run([sys.executable, *command], cwd=ROOT, check=True)
    print("All portfolio checks passed.")


if __name__ == "__main__":
    main()
