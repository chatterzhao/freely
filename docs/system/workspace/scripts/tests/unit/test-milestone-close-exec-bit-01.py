#!/usr/bin/env python3
"""RED/GREEN test for raw-20261210T142020Z: milestone-close is callable."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
ROOT = HERE.parent.parent.parent.parent.parent.parent.parent


def check_mode() -> tuple[bool, str]:
    r = subprocess.run(
        ["git", "-C", str(ROOT), "ls-files", "-s", "bin/milestone-close"],
        capture_output=True, text=True, timeout=10,
    )
    line = r.stdout.strip()
    if not line.startswith("100755 "):
        return False, f"index mode is not 100755: {line!r}"
    return True, "index mode 100755"


def check_wrapper() -> tuple[bool, str]:
    text = (ROOT / "bin/freely").read_text(encoding="utf-8", errors="replace")
    for line in text.splitlines():
        if "milestone-close" in line and "exec bash" in line:
            return True, "wrapper uses exec bash for milestone-close"
    return False, "wrapper does not use exec bash for milestone-close"


def main() -> int:
    results = [("T1", *check_mode()), ("T2", *check_wrapper())]
    for name, ok, msg in results:
        print(f"{name} {'PASS' if ok else 'FAIL'}: {msg}")
    passed = sum(1 for _, ok, _ in results if ok)
    print(f"{passed}/2 passed")
    return 0 if passed == 2 else 1


if __name__ == "__main__":
    sys.exit(main())
