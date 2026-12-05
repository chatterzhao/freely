#!/usr/bin/env python3
"""AT-301..AT-304 — raw-20261204T105048Z.

Orphan worktree prune must be auditable: dry-run by default, only tooling
residue may be removed, and registered / .git / business directories are
refused. Uses a real temp git repo so `git worktree list` is exercised.
"""
from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "worktree"))
import orphan_prune as op  # noqa: E402

OK = 0
BAD = 0


def expect(cond: bool, label: str) -> None:
    global OK, BAD
    if cond:
        OK += 1
        print(f"  [ok] {label}")
    else:
        BAD += 1
        print(f"  [FAIL] {label}")


def make_orphan(root: Path, name: str) -> Path:
    path = root / name
    (path / ".freely").mkdir(parents=True)
    (path / ".freely" / "config.toml").write_text("PROJECT_ROOT='x'\n", encoding="utf-8")
    (path / ".githooks").mkdir()
    (path / ".githooks" / "pre-commit").write_text("#!/bin/sh\n", encoding="utf-8")
    return path


def main() -> int:
    key = "20261130T073134Z"
    expect(op.normalize_raw_key(f"fix/raw-{key}-slug") == key, "raw key extracted from branch")
    try:
        op.normalize_raw_key("no-key")
    except ValueError:
        expect(True, "missing raw key rejected")
    else:
        expect(False, "missing raw key rejected")

    with tempfile.TemporaryDirectory(prefix="orphan-prune-") as td:
        base = Path(td)
        project = base / "project"
        wts = base / "project-worktrees"
        project.mkdir()
        wts.mkdir()
        subprocess.run(["git", "init", "-q", str(project)], check=True)
        subprocess.run(["git", "-C", str(project), "-c", "user.email=t@e", "-c", "user.name=t",
                        "commit", "--allow-empty", "-qm", "init"], check=True)

        orphan = make_orphan(wts, f"fix-raw-{key}-bootstrap")
        registered = wts / f"feature-raw-{key}-registered"
        subprocess.run(["git", "-C", str(project), "worktree", "add", "--detach",
                        str(registered)], check=True)
        (registered / ".freely").mkdir()
        (registered / ".freely" / "config.toml").write_text("PROJECT_ROOT='x'\n", encoding="utf-8")
        has_git = make_orphan(wts, f"fix-raw-{key}-git")
        (has_git / ".git").write_text("gitdir: elsewhere\n", encoding="utf-8")
        business = make_orphan(wts, f"fix-raw-{key}-business")
        (business / "src").mkdir()
        (business / "src" / "main.rs").write_text("fn main() {}\n", encoding="utf-8")
        foreign = make_orphan(wts, f"fix-raw-{key}-foreign")  # discovered by key, not foreign
        other_key = make_orphan(wts, "fix-raw-20261201T000000Z-other")

        registered_set = {registered.resolve()}
        candidates = {c.path.name: c for c in op.discover(wts, key, registered_set)}
        expect(candidates[orphan.name].status == "orphan", "tooling-only directory is orphan")
        expect(candidates[registered.name].status == "registered", "registered worktree refused")
        expect(candidates[has_git.name].status == "has-git", ".git directory refused")
        expect(candidates[business.name].status == "business-files", "business files refused")
        expect(foreign.name in candidates, "same key directories are discovered")
        expect(other_key.name not in candidates, "other raw key directories are not discovered")
        foreign_candidate = op.classify(other_key, key, registered_set)
        expect(foreign_candidate.status == "foreign-key" and not foreign_candidate.removable,
               "foreign-key directory refused")

        rc = op.apply(candidates.values(), force=False, reason="", dry_run=True)
        expect(rc == 0 and orphan.is_dir(), "dry-run leaves orphan on disk")
        expect((has_git / ".git").exists(), "dry-run does not touch .git directory")

        rc = op.apply(candidates.values(), force=True, reason="cleanup residue", dry_run=False)
        expect(not orphan.exists(), "force removes tooling-only orphan")
        expect(registered.is_dir() and has_git.is_dir() and business.is_dir(),
               "force keeps registered/.git/business directories")
        expect(rc == 1, "force reports refused candidates")

        # CLI: no --force defaults to dry-run; --force needs --reason.
        orphan2 = make_orphan(wts, f"fix-raw-{key}-cli")
        rc = op.main(["--project", str(project), "--worktrees-root", str(wts),
                      "--raw-key", key])
        expect(rc == 0 and orphan2.is_dir(), "CLI defaults to dry-run")
        rc = op.main(["--project", str(project), "--worktrees-root", str(wts),
                      "--raw-key", key, "--force"])
        expect(rc == 2 and orphan2.is_dir(), "CLI force without reason is refused")
        rc = op.main(["--project", str(project), "--worktrees-root", str(wts),
                      "--raw-key", key, "--force", "--reason", "cleanup residue"])
        expect(rc == 1 and not orphan2.exists(), "CLI force+reason removes only orphan")

    print(f"SUMMARY: {OK} ok, {BAD} failed")
    return 0 if BAD == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
