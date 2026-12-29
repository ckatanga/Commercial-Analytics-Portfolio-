"""Run each project's checks from its own directory, using this Python environment."""
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent


def main():
    for name in ("lab-economics", "farm-gis", "power-dispatch"):
        print(f"\nChecking {name}", flush=True)
        subprocess.run([sys.executable, "-m", "unittest", "discover", "-v"],
                       cwd=ROOT / name, check=True)
    subprocess.run([sys.executable, "audit_run.py"], cwd=ROOT / "power-dispatch", check=True)
    print("Portfolio checks complete.")


if __name__ == "__main__":
    main()
