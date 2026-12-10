#!/usr/bin/env python3
"""Tests for project_root_repair.py: stale PROJECT_ROOT after relocation.

Covers AT-001 (repair + audit) and AT-003 (healthy no-op / no-candidate).
Run from any cwd; ROOT is inferred from this file's location.
"""
from __future__ import annotations

import json
import os
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
HELPER = ROOT / "docs/system/workspace/scripts/runtime/project_root_repair.py"


def _make_project(base: pathlib.Path, name: str, project_root_value: str) -> pathlib.Path:
    p = base / name
    (p / ".freely" / "run").mkdir(parents=True)
    (p / "docs").mkdir(exist_ok=True)
    (p / "AGENTS.md").write_text("# Agents\n", encoding="utf-8")
    (p / ".freely" / "config.toml").write_text(
        f'PROJECT_ROOT = "{project_root_value}"\n'
        'FREELY_HOME = "/somewhere/else"\n'
        'AI_MODEL = ""\n',
        encoding="utf-8",
    )
    return p


def _run_helper(project: pathlib.Path, candidate: pathlib.Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        [
            sys.executable,
            str(HELPER),
            "--project",
            str(candidate),
            "--configured-root",
            str(project / ".freely" / "config.toml"),
        ],
        capture_output=True,
        text=True,
    )


def _read_project_root(project: pathlib.Path) -> str:
    for line in (project / ".freely" / "config.toml").read_text(encoding="utf-8").splitlines():
        if line.startswith("PROJECT_ROOT"):
            return line.split("=", 1)[1].strip().strip('"')
    raise AssertionError("PROJECT_ROOT missing")


def test_healthy_config_noop() -> None:
    with tempfile.TemporaryDirectory() as td:
        base = pathlib.Path(td)
        project = _make_project(base, "healthy", str(base / "healthy"))
        before = (project / ".freely" / "config.toml").read_bytes()
        r = _run_helper(project, project)
        assert r.returncode == 0, r.stderr
        assert "noop" in r.stdout, r.stdout
        assert (project / ".freely" / "config.toml").read_bytes() == before, "healthy config must not be touched"
    print("[PASS] AT-003a healthy config no-op")


def test_repair_after_relocation() -> None:
    with tempfile.TemporaryDirectory() as td:
        base = pathlib.Path(td)
        stale = str(base / "old-relocated-away")
        project = _make_project(base, "moved", stale)
        r = _run_helper(project, project)
        assert r.returncode == 0, r.stderr
        assert "repaired" in r.stdout, r.stdout
        assert _read_project_root(project) == str(project.resolve()), _read_project_root(project)
        audit = project / ".freely" / "run" / "project-root-repair-audit.jsonl"
        assert audit.exists(), "audit record missing"
        rec = json.loads(audit.read_text(encoding="utf-8").strip().splitlines()[-1])
        assert rec["from"] == stale, rec
        assert rec["to"] == str(project.resolve()), rec
        assert rec["reason"] == "project_relocation", rec
        assert "timestamp" in rec, rec
    print("[PASS] AT-001 repair config + audit")


def test_no_valid_candidate_is_failure() -> None:
    with tempfile.TemporaryDirectory() as td:
        base = pathlib.Path(td)
        stale = str(base / "old-relocated-away")
        project = _make_project(base, "moved", stale)
        non_freely = base / "not-a-freely-project"
        non_freely.mkdir()
        r = _run_helper(project, non_freely)
        assert r.returncode == 0, r.stderr
        assert "failed" in r.stdout, r.stdout
        assert _read_project_root(project) == stale, "must not rewrite config without a valid candidate"
        audit = project / ".freely" / "run" / "project-root-repair-audit.jsonl"
        assert not audit.exists(), "no audit record expected for failed repair"
    print("[PASS] AT-003b no-candidate failure")


if __name__ == "__main__":
    if not HELPER.exists():
        print(f"[RED] helper missing: {HELPER}", file=sys.stderr)
        sys.exit(1)
    test_healthy_config_noop()
    test_repair_after_relocation()
    test_no_valid_candidate_is_failure()
    print("all relocation-repair assertions passed")
