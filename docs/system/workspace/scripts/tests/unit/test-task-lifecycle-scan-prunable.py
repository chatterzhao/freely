#!/usr/bin/env python3
"""Regression test: task-lifecycle-scan must ignore prunable ghost worktrees.

raw-20261210T124316Z: after a project move, git worktree registrations whose
directories no longer exist are marked `prunable` by `git worktree list
--porcelain`. The scan used to index them as valid worktrees and emit ready
tasks pointing at non-existent directories.

The test builds a REAL temporary git repository with one worktree whose
directory is deleted (git marks it prunable) and one healthy worktree.
"""
import argparse
import importlib.util
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
MODULE = ROOT / "docs/system/workspace/scripts/runtime/task-lifecycle-scan.py"
GHOST_KEY = "20990101T000000Z"
VALID_KEY = "20990102T000000Z"


def load_module():
    runtime = str(MODULE.parent)
    lifecycle = str(MODULE.parent.parent / "lifecycle")
    sync = str(MODULE.parent.parent / "sync")
    for path in (runtime, lifecycle, sync):
        if path not in sys.path:
            sys.path.insert(0, path)
    spec = importlib.util.spec_from_file_location("scan_under_test", MODULE)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["scan_under_test"] = mod
    spec.loader.exec_module(mod)
    return mod


def git(*args, cwd):
    return subprocess.run(["git", *args], cwd=str(cwd),
                          capture_output=True, text=True, check=True)


class Fixture:
    def __init__(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.project = self.root / "proj"
        self.project.mkdir()
        git("init", "-q", cwd=self.project)
        git("config", "user.email", "test@example.com", cwd=self.project)
        git("config", "user.name", "test", cwd=self.project)
        (self.project / "README.md").write_text("test\n", encoding="utf-8")
        git("add", "README.md", cwd=self.project)
        git("commit", "-qm", "init", cwd=self.project)
        self.ghost = self.root / "proj-worktrees" / f"ghost-raw-{GHOST_KEY}"
        self.valid = self.root / "proj-worktrees" / f"valid-raw-{VALID_KEY}"
        git("worktree", "add", "-q", "-b", f"fix/raw-{GHOST_KEY}-ghost",
            str(self.ghost), cwd=self.project)
        git("worktree", "add", "-q", "-b", f"fix/raw-{VALID_KEY}-valid",
            str(self.valid), cwd=self.project)
        # Delete only the ghost directory; git keeps a prunable registration.
        shutil.rmtree(self.ghost)

    def close(self):
        try:
            git("worktree", "prune", cwd=self.project)
        except Exception:
            pass
        self.tmp.cleanup()


def at001() -> bool:
    mod = load_module()
    fx = Fixture()
    try:
        wts = mod.list_all_worktrees(fx.project)
        paths = [str(w["path"]) for w in wts]
        ok = all(fx.ghost not in Path(p).parents and Path(p) != fx.ghost for p in paths) \
            and not any(GHOST_KEY in p for p in paths) \
            and any(VALID_KEY in p for p in paths)
        print(f"[{'ok' if ok else 'FAIL'}] AT001 prunable worktree filtered out (got {paths})")
        return ok
    except Exception as exc:
        print(f"[FAIL] AT001 raised {type(exc).__name__}: {exc}")
        return False
    finally:
        fx.close()


def at002() -> bool:
    mod = load_module()
    fx = Fixture()
    try:
        ghost_found = mod.find_worktree(fx.project, GHOST_KEY)
        valid_found = mod.find_worktree(fx.project, VALID_KEY)
        ok = ghost_found is None and valid_found is not None and valid_found.is_dir()
        print(f"[{'ok' if ok else 'FAIL'}] AT002 find_worktree ignores ghost and keeps valid "
              f"(ghost={ghost_found}, valid={valid_found})")
        return ok
    except Exception as exc:
        print(f"[FAIL] AT002 raised {type(exc).__name__}: {exc}")
        return False
    finally:
        fx.close()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", choices=["at001", "at002"])
    args = ap.parse_args()
    tests = {"at001": at001, "at002": at002}
    selected = [args.only] if args.only else list(tests)
    passed = sum(1 for name in selected if tests[name]())
    print(f"SUMMARY: {passed} ok, {len(selected) - passed} failed")
    return 0 if passed == len(selected) else 1


if __name__ == "__main__":
    sys.exit(main())
