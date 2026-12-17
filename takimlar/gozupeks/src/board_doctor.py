import argparse
import importlib
import os
import subprocess
import sys
from typing import List

SCRIPT_DIR: str = os.path.dirname(os.path.abspath(__file__))
DEFAULT_INFERENCE_STEPS: int = 5
DIAGNOSTIC_REPORT: str = "diagnostic_report.txt"


def _check_package(package_name: str, import_name: str) -> bool:
    """Return True if *import_name* can be imported, otherwise False."""
    try:
        importlib.import_module(import_name)
        return True
    except Exception:
        return False


def _run_inference(sim_steps: int) -> None:
    """Run `board_inference.py --simulate <sim_steps>` and write stdout to *DIAGNOSTIC_REPORT*."""
    cmd = [
        sys.executable,
        os.path.join(SCRIPT_DIR, "board_inference.py"),
        "--simulate",
        str(sim_steps),
    ]
    try:
        result = subprocess.run(
            cmd,
            cwd=SCRIPT_DIR,
            capture_output=True,
            text=True,
            check=False,
        )
        output = (result.stdout or "") + (result.stderr or "")
    except Exception as e:
        output = f"Failed to execute board_inference: {e}"
    report_path = os.path.join(SCRIPT_DIR, DIAGNOSTIC_REPORT)
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(output.strip())
    print(output.strip())


def main(argv: List[str] | None = None) -> None:
    """Parse ``--simulate`` flag, warn if *scikit-learn* missing, then perform diagnostics and exit with code 0."""
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--simulate", action="store_true")
    args = parser.parse_args(argv)

    if not _check_package("scikit-learn", "sklearn"):
        sys.stderr.write("Warning: scikit-learn package is not installed.\n")

    if args.simulate:
        _run_inference(DEFAULT_INFERENCE_STEPS)

    sys.exit(0)


if __name__ == "__main__":
    main()
