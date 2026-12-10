#!/usr/bin/env python3
"""raw-20261210T113200Z / AT-001+AT-002: governance-check must keep working
when ripgrep is unavailable.

Baseline (develop) uses `rg` in 16 existence checks with no preflight; on a host
without `rg` every check fails and the tool reports thousands of false
"missing field" errors for documents that actually contain the fields.

The fix adds a marked compat shim near the top of governance-check. This test
extracts the REAL shim block (no copied logic) and executes it in a PATH where
`rg` is absent, verifying fixed-string and regex existence checks behave.
"""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile
from pathlib import Path

SRC = Path(__file__).resolve().parents[5]
if "--source-dir" in sys.argv:
    SRC = Path(sys.argv[sys.argv.index("--source-dir") + 1]).resolve()

GOV = SRC / "docs/system/workspace/scripts/quality/governance-check"
OK = 0
BAD = 0


def check(cond: bool, label: str) -> None:
    global OK, BAD
    if cond:
        OK += 1
        print("  [ok] " + label)
    else:
        BAD += 1
        print("  [FAIL] " + label)


def main() -> int:
    print(f"governance-check rg fallback source: {SRC}")
    if not GOV.is_file():
        check(False, "governance-check exists")
        print(f"SUMMARY: {OK} ok, {BAD} failed")
        return 1
    text = GOV.read_text(encoding="utf-8", errors="replace")

    print("=== STATIC: shim markers and guard ===")
    check("# BEGIN rg compat shim" in text, "S1 BEGIN marker present")
    check("# END rg compat shim" in text, "S2 END marker present")
    check("command -v rg" in text, "S3 shim guarded by command -v rg")
    check('grep "$_matcher"' in text or "grep -E" in text,
          "S4 shim falls back to grep")
    check(text.count("rg -n") >= 14, "S5 existing check sites unchanged")

    if "# BEGIN rg compat shim" not in text or "# END rg compat shim" not in text:
        print(f"SUMMARY: {OK} ok, {BAD} failed")
        return 1

    start = text.index("# BEGIN rg compat shim")
    end = text.index("# END rg compat shim") + len("# END rg compat shim")
    shim = text[start:end]

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        shim_file = tmp / "shim.sh"
        shim_file.write_text(shim, encoding="utf-8")
        with_field = tmp / "with.md"
        with_field.write_text("- promoted_issue_path: docs/B2-docs/x.md\n", encoding="utf-8")
        without = tmp / "without.md"
        without.write_text("- title: x\n", encoding="utf-8")

        env = dict(os.environ)
        env["PATH"] = "/usr/bin:/bin"  # no rg here

        def run(pattern: str, fixture: Path) -> subprocess.CompletedProcess:
            return subprocess.run(
                ["bash", "-c",
                 f'source "{shim_file}"; rg -n --fixed-strings "{pattern}" "{fixture}"'],
                capture_output=True, text=True, timeout=20, env=env,
            )

        print("=== BEHAVIOUR: real shim, rg absent ===")
        hit = run("promoted_issue_path:", with_field)
        check(hit.returncode == 0 and "promoted_issue_path:" in hit.stdout,
              "E1 fixed-string check finds present field (no false FAIL)")
        miss = run("promoted_issue_path:", without)
        check(miss.returncode == 1,
              "E2 fixed-string check still fails when field truly absent")

        regex_hit = subprocess.run(
            ["bash", "-c",
             f'source "{shim_file}"; rg -n "^[- ]*title:\\s*x$" "{without}"'],
            capture_output=True, text=True, timeout=20, env=env,
        )
        check(regex_hit.returncode == 0, "E3 regex -n check works via grep -E")

    print(f"SUMMARY: {OK} ok, {BAD} failed")
    return 0 if BAD == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
