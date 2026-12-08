#!/usr/bin/env python3
"""Regression test: `freely wt-fleet-status` must be a registered CLI command.

AT-001 (unit): the runtime/freely main() dispatch block contains a `wt-fleet-status` case.
AT-002 (end-to-end): `freely wt-fleet-status --project <root>` works from another cwd
(exit 0, emits the WORKTREE table, no "unknown command").
"""
from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path
import windows_test_support as wbs  # raw-20261207T095011Z: no WSL shim

DISPATCH_RE = re.compile(r'^    ([a-z][a-z0-9-]*)\)\s', re.M)
MAIN_BLOCK_RE = re.compile(
    r'(?:^|\n)main\(\) \{.*?\n  case "\$cmd" in\n(.*?)\n  esac', re.S
)


def find_root(start: Path) -> Path:
    for anc in [start] + list(start.parents):
        if (anc / ".git").exists():
            return anc
    return start


ROOT = find_root(Path(__file__).resolve())


def at001() -> int:
    runtime = ROOT / "docs/system/workspace/scripts/runtime/freely"
    text = runtime.read_text(encoding="utf-8", errors="replace")
    m = MAIN_BLOCK_RE.search(text)
    if not m:
        print("FAIL at-001: main() dispatch block not found")
        return 1
    cmds = set(DISPATCH_RE.findall(m.group(1)))
    if "wt-fleet-status" in cmds:
        print("PASS at-001: dispatch exposes wt-fleet-status")
        return 0
    print("FAIL at-001: dispatch missing wt-fleet-status")
    return 1


def at002() -> int:
    env = dict(os.environ)
    pybin = "/workspace/.bin"
    if os.path.isdir(pybin):
        env["PATH"] = pybin + os.pathsep + env.get("PATH", "")
    cmd = [wbs.bash(), str(ROOT / "bin/freely"), "wt-fleet-status", "--project", str(ROOT)]
    try:
        r = subprocess.run(cmd, cwd="/tmp", capture_output=True, text=True, timeout=180, env=env)
    except subprocess.TimeoutExpired:
        print("FAIL at-002: freely wt-fleet-status returned unknown command (timeout)")
        return 1
    out = (r.stdout or "") + (r.stderr or "")
    if r.returncode == 0 and "WORKTREE" in out and "unknown command" not in out:
        print("PASS at-002: freely wt-fleet-status callable from other cwd")
        return 0
    print("FAIL at-002: freely wt-fleet-status returned unknown command")
    return 1


CASES = {"at-001": at001, "at-002": at002}


def main() -> int:
    if len(sys.argv) > 1:
        case = CASES.get(sys.argv[1])
        if case is None:
            print(f"unknown case: {sys.argv[1]}", file=sys.stderr)
            return 2
        return case()
    rc = 0
    for name in ("at-001", "at-002"):
        rc |= CASES[name]()
    return 0 if rc == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
