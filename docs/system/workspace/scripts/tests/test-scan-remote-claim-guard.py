#!/usr/bin/env python3
"""RED/GREEN test for raw-20261211T073212Z: scan remote-claim doing guard.

Set SCAN_SCRIPT to a baseline copy of task-lifecycle-scan.py to reproduce RED.
Default target is the script in this worktree (GREEN after fix).
"""
from __future__ import annotations

import importlib.util
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve()
ROOT = HERE.parent.parent.parent.parent.parent.parent
DEFAULT_SCRIPT = ROOT / "docs/system/workspace/scripts/runtime/task-lifecycle-scan.py"
SCRIPT = Path(os.environ.get("SCAN_SCRIPT", str(DEFAULT_SCRIPT)))


def load_module():
    # The scan script imports sibling runtime modules by bare name.
    sys.path.insert(0, str(ROOT / "docs/system/workspace/scripts/runtime"))
    sys.path.insert(0, str(SCRIPT.parent))
    spec = importlib.util.spec_from_file_location("tlscan_under_test", str(SCRIPT))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def make_repo_with_remote(tmp: Path) -> Path:
    bare = tmp / "remote.git"
    work = tmp / "work"
    subprocess.run(["git", "init", "--bare", "-q", str(bare)], check=True)
    subprocess.run(["git", "init", "-q", str(work)], check=True)
    subprocess.run(["git", "-C", str(work), "config", "user.email", "t@t"], check=True)
    subprocess.run(["git", "-C", str(work), "config", "user.name", "t"], check=True)
    (work / "f").write_text("x")
    subprocess.run(["git", "-C", str(work), "add", "f"], check=True)
    subprocess.run(["git", "-C", str(work), "commit", "-qm", "init"], check=True)
    subprocess.run(["git", "-C", str(work), "remote", "add", "origin", str(bare)], check=True)
    subprocess.run(["git", "-C", str(work), "push", "-q", "origin", "HEAD:refs/heads/main"], check=True)
    for br in ["fix/raw-20260101T000000Z-x", "feature/raw-20260102T000000Z-y", "fix/unrelated"]:
        subprocess.run(
            ["git", "-C", str(work), "push", "-q", "origin", f"HEAD:refs/heads/{br}"],
            check=True,
        )
    return work


def check_t1() -> tuple[bool, str]:
    try:
        mod = load_module()
        fn = getattr(mod, "list_remote_claimed_keys", None)
        if fn is None:
            return False, "list_remote_claimed_keys missing"
        with tempfile.TemporaryDirectory() as td:
            repo = make_repo_with_remote(Path(td))
            got = fn(repo)
        expected = {
            "20260101T000000Z": ["fix/raw-20260101T000000Z-x"],
            "20260102T000000Z": ["feature/raw-20260102T000000Z-y"],
        }
        if got != expected:
            return False, f"mapping mismatch: {got!r}"
        return True, "remote branch → raw key mapping correct"
    except Exception as exc:
        return False, f"T1 error: {exc}"


def check_t2() -> tuple[bool, str]:
    text = SCRIPT.read_text(encoding="utf-8", errors="replace")
    if "1c_remote_claimed" not in text or "claimed_by" not in text:
        return False, "scan decision tree has no remote-claimed doing branch"
    return True, "doing branch present"


def check_t3() -> tuple[bool, str]:
    cp = subprocess.run(
        [sys.executable, str(SCRIPT), "--help"],
        capture_output=True, text=True, timeout=30,
    )
    if "--include-claimed" not in (cp.stdout + cp.stderr):
        return False, "--include-claimed flag missing from CLI help"
    return True, "--include-claimed registered"


def main() -> int:
    results = [("T1", *check_t1()), ("T2", *check_t2()), ("T3", *check_t3())]
    for name, ok, msg in results:
        print(f"{name} {'PASS' if ok else 'FAIL'}: {msg}")
    passed = sum(1 for _, ok, _ in results if ok)
    print(f"{passed}/3 passed")
    return 0 if passed == 3 else 1


if __name__ == "__main__":
    sys.exit(main())
