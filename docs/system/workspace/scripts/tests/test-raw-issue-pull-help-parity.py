#!/usr/bin/env python3
"""raw-20261210T112350Z / AT-001+AT-002: help contract parity for raw-issue-pull.

The top-level `freely --help` usage line for raw-issue-pull must declare exactly
the parameters the implementation (`docs/system/workspace/scripts/sync/raw-issue-pull`)
accepts. Before the fix, the top-level line declared `--project`, which the
implementation rejects with `Unknown: --project`; this made dogfooding fail when
following the help text.

Design anchors:
  * docs/system/workspace/scripts/sync/raw-issue-pull:7   (implementation usage)
  * docs/system/workspace/scripts/sync/raw-issue-pull:57  (why --project is absent by design)
  * docs/system/workspace/scripts/runtime/freely:1106     (the drifting declaration)

The test is intentionally end-to-end first: it executes `freely --help` and
`freely raw-issue-pull --help` rather than only grepping files.
"""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parents[5]
if "--source-dir" in sys.argv:
    SRC = Path(sys.argv[sys.argv.index("--source-dir") + 1]).resolve()

OK = 0
BAD = 0


def ok(label: str) -> None:
    global OK
    OK += 1
    print("  [ok] " + label)


def bad(label: str) -> None:
    global BAD
    BAD += 1
    print("  [FAIL] " + label)


def check(cond: bool, label: str) -> None:
    (ok if cond else bad)(label)


def run_freely(args: list[str]) -> str:
    proc = subprocess.run(
        ["bash", str(SRC / "bin" / "freely"), *args],
        cwd=str(SRC), capture_output=True, text=True, timeout=30,
    )
    return proc.stdout + proc.stderr


def top_line_from_help(help_text: str) -> str:
    for line in help_text.splitlines():
        if "freely raw-issue-pull" in line and line.strip().startswith("freely raw-issue-pull"):
            return line
    return ""


def main() -> int:
    print(f"help-parity source: {SRC}")
    print("=== E2E: freely --help ===")

    top_help = run_freely(["--help"])
    top_line = top_line_from_help(top_help)
    check(bool(top_line), "E1 top-level help declares raw-issue-pull")
    check("--project" not in top_line, "E2 top-level help has NO phantom --project")
    check("--platform" in top_line, "E3 top-level help declares --platform")

    print("=== E2E: freely raw-issue-pull --help ===")
    impl_help = run_freely(["raw-issue-pull", "--help"])
    check("--raw-key" in impl_help, "E4 implementation declares --raw-key")
    check("--target" in impl_help, "E5 implementation declares --target")
    check("--platform" in impl_help, "E6 implementation declares --platform")
    check("--project" not in impl_help, "E7 implementation has no --project (regression)")

    print("=== E2E: --project is still rejected by design ===")
    rejected = run_freely([
        "raw-issue-pull", "--raw-key", "20261210T112350Z", "--project", "/tmp",
    ])
    check("Unknown: --project" in rejected,
          "E8 --project still rejected (no accidental implementation)")

    print("=== STATIC: runtime usage source line ===")
    runtime = (SRC / "docs/system/workspace/scripts/runtime/freely").read_text(
        encoding="utf-8", errors="replace"
    )
    runtime_line = ""
    for line in runtime.splitlines():
        if "freely raw-issue-pull" in line and "--raw-key" in line:
            runtime_line = line
            break
    check("--project" not in runtime_line, "S1 runtime usage source has no --project")
    check("--platform" in runtime_line, "S2 runtime usage source has --platform")

    print(f"SUMMARY: {OK} ok, {BAD} failed")
    return 0 if BAD == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
