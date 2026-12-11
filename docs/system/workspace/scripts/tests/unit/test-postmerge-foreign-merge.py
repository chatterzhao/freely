#!/usr/bin/env python3
"""RED/GREEN for raw-20261210T052725Z.

A raw-key merge of a DIFFERENT branch must not be attributed as "this branch
was merged then got post-merge additions". classify() must set
superseded_by_foreign_merge / foreign_merge=true / has_merge=false.
"""
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
GUARD = ROOT / "docs/system/workspace/scripts/worktree/postmerge_commit_guard.py"


def git(cwd, *args):
    r = subprocess.run(["git", "-C", str(cwd), *args], cwd=cwd,
                       text=True, capture_output=True)
    if r.returncode != 0:
        raise RuntimeError(f"git {args}: {r.stderr[:300]}")
    return r.stdout.strip()


def main():
    td = Path(tempfile.mkdtemp(prefix="foreign-merge-"))
    try:
        repo = td / "repo"; repo.mkdir()
        subprocess.run(["git", "init", "-q", "-b", "develop", str(repo)], cwd=repo)
        git(repo, "config", "user.name", "tester")
        git(repo, "config", "user.email", "t@e.com")
        (repo / "base").write_text("base\n"); git(repo, "add", "base")
        git(repo, "commit", "-qm", "init")
        base = git(repo, "rev-parse", "HEAD")

        # Foreign implementation branch of the SAME raw key, merged to develop.
        git(repo, "checkout", "-qb", "fix/raw-20261104T080305Z-b1", base)
        (repo / "foreign").write_text("foreign\n"); git(repo, "add", "foreign")
        git(repo, "commit", "-qm", "foreign implementation")
        foreign = git(repo, "rev-parse", "HEAD")
        git(repo, "checkout", "-q", "develop")
        git(repo, "merge", "-q", "--no-ff", "-m",
            "Merge branch 'fix/raw-20261104T080305Z-b1' into develop", foreign)

        # Parallel implementation branch (older base, NOT containing foreign tip).
        git(repo, "checkout", "-qb", "fix/raw-20261104T080305Z-schema-corpus-scale", base)
        (repo / "parallel").write_text("parallel\n"); git(repo, "add", "parallel")
        git(repo, "commit", "-qm", "parallel implementation")

        out = subprocess.run(
            ["python3", str(GUARD), "--project", str(repo),
             "--branch", "fix/raw-20261104T080305Z-schema-corpus-scale",
             "--target", "develop"],
            cwd=repo, text=True, capture_output=True,
        )
        assert out.returncode == 0, out.stderr
        d = json.loads(out.stdout)
        assert d.get("foreign_merge") is True, d
        assert d.get("has_merge") is False, d
        assert d.get("scenario") == "superseded_by_foreign_merge", d
        print("OK_FOREIGN_MERGE_CLASSIFIED")
        print("OK_OWN_MERGE_NOT_FABRICATED")
    finally:
        shutil.rmtree(td, ignore_errors=True)


if __name__ == "__main__":
    main()
