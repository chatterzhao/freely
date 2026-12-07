#!/usr/bin/env python3
"""Regression test: `freely test-lane` and `freely check-epics-map` are registered.

AT-001 (unit): runtime/freely main() dispatch contains both cases.
AT-002 (end-to-end): both commands are callable via bin/freely from another cwd
(check-epics-map --project exits 0 with epics-map output; test-lane --help exits 0
with Usage, no "unknown command").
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
NAMES = ("test-lane", "check-epics-map")


def find_root(start: Path) -> Path:
    for anc in [start] + list(start.parents):
        if (anc / ".git").exists():
            return anc
    return start


ROOT = find_root(Path(__file__).resolve())


def at001() -> int:
    text = (ROOT / "docs/system/workspace/scripts/runtime/freely").read_text(
        encoding="utf-8", errors="replace")
    m = MAIN_BLOCK_RE.search(text)
    if not m:
        print("FAIL at-001: main() dispatch block not found")
        return 1
    cmds = set(DISPATCH_RE.findall(m.group(1)))
    missing = [n for n in NAMES if n not in cmds]
    if missing:
        print("FAIL at-001: dispatch missing test-lane/check-epics-map")
        return 1
    print("PASS at-001: dispatch exposes test-lane and check-epics-map")
    return 0


def _run(args: list[str]) -> subprocess.CompletedProcess:
    env = dict(os.environ)
    if os.path.isdir("/workspace/.bin"):
        env["PATH"] = "/workspace/.bin" + os.pathsep + env.get("PATH", "")
    return subprocess.run(args, cwd="/tmp", capture_output=True, text=True, timeout=180, env=env)


def at002() -> int:
    ok = True
    c1 = _run([wbs.bash(), str(ROOT / "bin/freely"), "check-epics-map", "--project", str(ROOT)])
    o1 = (c1.stdout or "") + (c1.stderr or "")
    if not (c1.returncode == 0 and "epics-map" in o1 and "unknown command" not in o1):
        ok = False
    c2 = _run([wbs.bash(), str(ROOT / "bin/freely"), "test-lane", "--help"])
    o2 = (c2.stdout or "") + (c2.stderr or "")
    if not (c2.returncode == 0 and "Usage" in o2 and "unknown command" not in o2):
        ok = False
    if ok:
        print("PASS at-002: test-lane and check-epics-map callable from other cwd")
        return 0
    print("FAIL at-002: command returned unknown command")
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
    for n in NAMES_CASES:
        rc |= CASES[n]()
    return 0 if rc == 0 else 1


NAMES_CASES = ("at-001", "at-002")

if __name__ == "__main__":
    raise SystemExit(main())
