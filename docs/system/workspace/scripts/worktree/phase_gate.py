#!/usr/bin/env python3
"""Step 0b phase gate for pr-create-guarded (raw-20261128T125145Z).

Policy lives in ``lifecycle/dropped_lane.py`` (single source, raw-20261129T064402Z):

  absorbed              -> allow  (caller still runs replica reconciliation)
  dropped + docs only    -> allow  (closeout docs carry judgment evidence)
  dropped + code path    -> deny   (dropped must never carry implementation)
  proposed / unknown     -> deny

This module only adapts that verdict to the CLI shape pr-create expects; it
re-exports ``GOVERNANCE_DOC_PREFIXES`` so t-phase-gate-01.sh can keep comparing
it against governance-merge-gate's literal whitelist.

Usage:
  python3 phase_gate.py --project <root> --raw-key raw-<key> [--base develop]

Exit 0: allowed (message on stdout). Exit 1: denied (reason on stderr).
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "lifecycle"))
from dropped_lane import (  # noqa: E402,F401  (re-exported on purpose)
    GOVERNANCE_DOC_PREFIXES,
    LANE_ABSORBED,
    LANE_DENY,
    LANE_DROPPED_DOCS_ONLY,
    classify,
    code_paths_among,
    read_phase_state,
)

#: Backwards-compatible alias (older callers imported `read_phase`).
read_phase = read_phase_state


def evaluate(phase: str, changed_paths: list[str]) -> tuple[bool, str]:
    lane, message = classify(phase, changed_paths)
    return lane != LANE_DENY, message


def changed_paths(project: Path, base: str) -> list[str]:
    result = subprocess.run(
        ["git", "-C", str(project), "diff", "--name-only", f"{base}...HEAD"],
        capture_output=True, text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or "git diff failed")
    return [line.strip() for line in result.stdout.splitlines() if line.strip()]


def main() -> int:
    parser = argparse.ArgumentParser(description="Step 0b phase gate")
    parser.add_argument("--project", required=True)
    parser.add_argument("--raw-key", required=True)
    parser.add_argument("--base", default="develop")
    args = parser.parse_args()

    project = Path(args.project).resolve()
    issue_file = project / "docs/B1-docs" / args.raw_key / "issue.md"
    if not issue_file.is_file():
        print(f"[phase-gate] B1 issue not found: {issue_file.relative_to(project)}",
              file=sys.stderr)
        return 1
    phase = read_phase_state(issue_file)
    try:
        paths = changed_paths(project, args.base)
    except RuntimeError as exc:
        print(f"[phase-gate] cannot diff against '{args.base}': {exc}", file=sys.stderr)
        return 2
    allowed, message = evaluate(phase, paths)
    print(message, file=sys.stdout if allowed else sys.stderr)
    return 0 if allowed else 1


if __name__ == "__main__":
    sys.exit(main())
