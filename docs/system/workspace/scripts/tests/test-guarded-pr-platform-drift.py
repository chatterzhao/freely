#!/usr/bin/env python3
"""Regression test: guarded_pr_update must fail closed when git remotes expose a
platform that the (possibly stale) worktree config omits (raw-20261201T055620Z).

AT-001: configured=[gitee], remote=[github,gitee] -> success=False, error names github.
AT-002: detected_git_remote_platforms() maps git remote URLs to platforms.
"""
from __future__ import annotations

import importlib.util
import os
import sys
import types
from pathlib import Path


def find_root(start: Path) -> Path:
    for anc in [start] + list(start.parents):
        if (anc / ".git").exists():
            return anc
    return start


ROOT = find_root(Path(__file__).resolve())
SYNC = ROOT / "docs/system/workspace/scripts/sync"
RUNTIME = ROOT / "docs/system/workspace/scripts/runtime"
for p in (str(SYNC), str(RUNTIME)):
    if p not in sys.path:
        sys.path.insert(0, p)
os.environ.setdefault("FREELY_PROJECT_ROOT", str(ROOT))


def load_adapter():
    spec = importlib.util.spec_from_file_location("platform_adapter_drift", SYNC / "platform-adapter.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def at001() -> int:
    mod = load_adapter()
    if not hasattr(mod, "detected_git_remote_platforms"):
        print("FAIL at-001: drift not detected (detected_git_remote_platforms missing)")
        return 1
    mod.configured_platforms = lambda: ["gitee"]
    mod.detected_git_remote_platforms = lambda: ["github", "gitee"]
    mod.run_text = lambda *a, **k: types.SimpleNamespace(returncode=0, stdout="deadbeef\n", stderr="")
    r = mod.guarded_pr_update("fix/x")
    if isinstance(r, dict) and r.get("success") is False and "github" in str(r.get("error", "")):
        print("PASS at-001: drifted platform fails closed")
        return 0
    print("FAIL at-001: drift not detected (returned without guard)")
    return 1


def at002() -> int:
    mod = load_adapter()
    if not hasattr(mod, "detected_git_remote_platforms"):
        print("FAIL at-002: detected_git_remote_platforms missing")
        return 1
    out = ("origin\tgit@gitee.com:a/b.git (fetch)\n"
           "origin\tgit@gitee.com:a/b.git (push)\n"
           "gh\tgit@github.com:c/d.git (push)\n")
    mod.run_text = lambda *a, **k: types.SimpleNamespace(returncode=0, stdout=out, stderr="")
    det = mod.detected_git_remote_platforms()
    if set(det) == {"github", "gitee"}:
        print("PASS at-002: remote platforms detected")
        return 0
    print(f"FAIL at-002: unexpected detected platforms {det}")
    return 1


CASES = {"at-001": at001, "at-002": at002}


def main() -> int:
    if len(sys.argv) > 1:
        fn = CASES.get(sys.argv[1])
        if fn is None:
            print(f"unknown case: {sys.argv[1]}", file=sys.stderr)
            return 2
        return fn()
    rc = 0
    for n in ("at-001", "at-002"):
        rc |= CASES[n]()
    return 0 if rc == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
