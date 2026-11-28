#!/usr/bin/env python3
"""AT-001 (raw-20261128T125145Z): Step 0b must allow docs-only dropped closeout PRs.

Baseline: docs/system/workspace/scripts/worktree/phase_gate.py does not exist, so
every quadrant is unjudgeable — pr-create-guarded Step 0b only accepts absorbed
and blocks dropped governance-doc PRs permanently.

GREEN: phase_gate.py classifies phase+changed-paths:
  dropped + governance docs only  -> allow (docs-only closeout)
  dropped + any code path         -> deny (lists code files)
  absorbed                        -> allow
  proposed / unknown              -> deny
"""
from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SRC = Path(__file__).resolve().parents[5]
if "--source-dir" in sys.argv:
    SRC = Path(sys.argv[sys.argv.index("--source-dir") + 1]).resolve()

GATE = SRC / "docs/system/workspace/scripts/worktree/phase_gate.py"
GOVERNANCE_ISSUE = "docs/B1-docs/raw-20260101T000000Z/issue.md"

OK = 0
BAD = 0


def check(cond: bool, label: str, detail: str = "") -> None:
    global OK, BAD
    if cond:
        OK += 1
        print("  [ok] " + label)
    else:
        BAD += 1
        print("  [FAIL] " + label + (" — " + detail if detail else ""))


def _git(repo: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=str(repo), check=True,
                   capture_output=True, text=True)


def _make_repo(tmp: Path, phase: str, files: dict[str, str]) -> Path:
    repo = tmp / "repo"
    repo.mkdir(parents=True)
    _git(repo, "init", "-q", "-b", "develop")
    _git(repo, "config", "user.email", "at@example.invalid")
    _git(repo, "config", "user.name", "AT")
    base = repo / GOVERNANCE_ISSUE
    base.parent.mkdir(parents=True, exist_ok=True)
    base.write_text(f"---\nlocal_id: raw-20260101T000000Z\nphase_state: {phase}\n---\n\n# raw\n",
                    encoding="utf-8")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", "base")
    _git(repo, "checkout", "-q", "-b", "fix/raw-20260101T000000Z-case")
    for rel, content in files.items():
        p = repo / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", "case")
    return repo


def _run(repo: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run([sys.executable, str(GATE), "--project", str(repo),
                           "--raw-key", "raw-20260101T000000Z", "--base", "develop"],
                          capture_output=True, text=True, timeout=120)


def main() -> None:
    print("AT-001 source: " + str(SRC))
    if not GATE.is_file():
        check(False, "S0 phase_gate module exists", "missing " + str(GATE))
        print("SUMMARY: " + str(OK) + " ok, " + str(BAD) + " failed")
        sys.exit(1)

    tmp = Path(tempfile.mkdtemp(prefix="at-phase-gate-"))
    try:
        print("=== quadrant: dropped + governance docs only -> allow ===")
        repo = _make_repo(tmp / "q1", "dropped",
                          {"docs/B1-docs/raw-20260101T000000Z/brainstorms.md": "# dropped why\n"})
        r = _run(repo)
        check(r.returncode == 0, "Q1 dropped+docs rc=0",
              f"rc={r.returncode} out={r.stdout.strip()[:160]} err={r.stderr.strip()[:160]}")
        check("docs-only closeout" in (r.stdout + r.stderr), "Q1 prints docs-only closeout marker")

        print("=== quadrant: dropped + code path -> deny ===")
        repo = _make_repo(tmp / "q2", "dropped",
                          {"docs/system/workspace/scripts/worktree/zz-probe": "x\n"})
        r = _run(repo)
        check(r.returncode != 0, "Q2 dropped+code rc!=0", f"rc={r.returncode}")
        check("zz-probe" in (r.stdout + r.stderr), "Q2 names the offending code file")

        print("=== quadrant: absorbed -> allow ===")
        repo = _make_repo(tmp / "q3", "absorbed",
                          {"docs/B2-docs/x/y/raw-20260101T000000Z/prd.md": "# prd\n"})
        r = _run(repo)
        check(r.returncode == 0, "Q3 absorbed rc=0",
              f"rc={r.returncode} err={r.stderr.strip()[:160]}")

        print("=== quadrant: proposed -> deny ===")
        repo = _make_repo(tmp / "q4", "proposed",
                          {"docs/B1-docs/raw-20260101T000000Z/brainstorms.md": "# wip\n"})
        r = _run(repo)
        check(r.returncode != 0, "Q4 proposed rc!=0", f"rc={r.returncode}")

        print("=== boundary: dropped + bin/ -> deny ===")
        repo = _make_repo(tmp / "q5", "dropped", {"bin/zz-probe": "#!/bin/sh\n"})
        r = _run(repo)
        check(r.returncode != 0, "Q5 dropped+bin rc!=0", f"rc={r.returncode}")

        print("=== boundary: dropped + milestone/agents docs -> allow ===")
        repo = _make_repo(tmp / "q6", "dropped",
                          {"docs/milestones.md": "## M-x\n",
                           "docs/system/workspace/agents/zz-agent.md": "# a\n"})
        r = _run(repo)
        check(r.returncode == 0, "Q6 dropped+governance extras rc=0",
              f"rc={r.returncode} err={r.stderr.strip()[:160]}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    print("SUMMARY: " + str(OK) + " ok, " + str(BAD) + " failed")
    sys.exit(1 if BAD else 0)


if __name__ == "__main__":
    main()
