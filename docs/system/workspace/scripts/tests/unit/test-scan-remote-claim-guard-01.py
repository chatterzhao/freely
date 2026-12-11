#!/usr/bin/env python3
"""Unit test: remote fix/feature branch → raw key mapping (raw-20261211T073212Z)."""
from __future__ import annotations

import importlib.util
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve()
ROOT = HERE.parent.parent.parent.parent.parent.parent.parent
SCRIPT = ROOT / "docs/system/workspace/scripts/runtime/task-lifecycle-scan.py"


def test_remote_branch_mapping():
    sys.path.insert(0, str(SCRIPT.parent))
    spec = importlib.util.spec_from_file_location("tlscan_unit", str(SCRIPT))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        bare, work = tmp / "remote.git", tmp / "work"
        subprocess.run(["git", "init", "--bare", "-q", str(bare)], check=True)
        subprocess.run(["git", "init", "-q", str(work)], check=True)
        subprocess.run(["git", "-C", str(work), "config", "user.email", "t@t"], check=True)
        subprocess.run(["git", "-C", str(work), "config", "user.name", "t"], check=True)
        (work / "f").write_text("x")
        subprocess.run(["git", "-C", str(work), "add", "f"], check=True)
        subprocess.run(["git", "-C", str(work), "commit", "-qm", "init"], check=True)
        subprocess.run(["git", "-C", str(work), "remote", "add", "origin", str(bare)], check=True)
        for br in ["fix/raw-20260101T000000Z-a", "feature/raw-20260102T000000Z-b", "chore/other"]:
            subprocess.run(["git", "-C", str(work), "push", "-q", "origin", f"HEAD:refs/heads/{br}"], check=True)
        got = mod.list_remote_claimed_keys(work)
    assert got == {
        "20260101T000000Z": ["fix/raw-20260101T000000Z-a"],
        "20260102T000000Z": ["feature/raw-20260102T000000Z-b"],
    }, got
    print("PASS: remote branch → raw key mapping")
    return True


if __name__ == "__main__":
    sys.exit(0 if test_remote_branch_mapping() else 1)
