#!/usr/bin/env python3
"""Step 0b phase gate for pr-create-guarded (raw-20261128T125145Z).

Policy (single source with governance-merge-gate's dropped whitelist):

  absorbed              -> allow  (caller still runs replica reconciliation)
  dropped + docs only    -> allow  (closeout docs carry judgment evidence)
  dropped + code path    -> deny   (dropped must never carry implementation)
  proposed / unknown     -> deny

Usage:
  python3 phase_gate.py --project <root> --raw-key raw-<key> [--base develop]

Exit 0: allowed (message on stdout). Exit 1: denied (reason on stderr).
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

#: Governance-doc prefixes a dropped raw may still ship. Must stay identical to
#: the tuple guarded in governance-merge-gate ("dropped validation" block);
#: t-phase-gate-01.sh fails if the two drift.
GOVERNANCE_DOC_PREFIXES = (
    "docs/B1-docs/",
    "docs/B2-docs/",
    "docs/milestones.md",
    "AGENTS.md",
    "docs/system/workspace/agents/",
)


def code_paths_among(paths: list[str]) -> list[str]:
    return [p for p in paths if not p.startswith(GOVERNANCE_DOC_PREFIXES)]


def read_phase(issue_file: Path) -> str:
    """Read phase_state from an issue frontmatter without requiring PyYAML."""
    try:
        text = issue_file.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""
    if not text.startswith("---"):
        return ""
    end = text.find("\n---", 3)
    if end == -1:
        return ""
    m = re.search(r"^phase_state:\s*['\"]?([A-Za-z_]+)['\"]?\s*$", text[:end], re.M)
    return m.group(1) if m else ""


def evaluate(phase: str, changed_paths: list[str]) -> tuple[bool, str]:
    if phase == "absorbed":
        return True, "phase_state=absorbed ✓"
    if phase == "dropped":
        if not changed_paths:
            return False, (
                "phase_state=dropped but the branch has no changes against base; "
                "nothing to merge."
            )
        code = code_paths_among(changed_paths)
        if code:
            shown = ", ".join(code[:5]) + ("..." if len(code) > 5 else "")
            return False, (
                "phase_state=dropped but the branch carries "
                f"{len(code)} code file(s) beyond governance docs: {shown}\n"
                "dropped means the issue was abandoned WITHOUT code changes. "
                "Use 'absorbed' (with absorbed_into) for implementation work."
            )
        return True, "phase_state=dropped (docs-only closeout) ✓"
    return False, (
        f"phase_state is '{phase or '<empty>'}', not 'absorbed'.\n"
        "The raw issue must be absorbed (implementation) or dropped with a "
        "docs-only closeout before creating a PR."
    )


def changed_paths(project: Path, base: str) -> list[str]:
    r = subprocess.run(
        ["git", "-C", str(project), "diff", "--name-only", f"{base}...HEAD"],
        capture_output=True, text=True,
    )
    if r.returncode != 0:
        raise RuntimeError(r.stderr.strip() or "git diff failed")
    return [ln.strip() for ln in r.stdout.splitlines() if ln.strip()]


def main() -> int:
    ap = argparse.ArgumentParser(description="Step 0b phase gate")
    ap.add_argument("--project", required=True)
    ap.add_argument("--raw-key", required=True)
    ap.add_argument("--base", default="develop")
    args = ap.parse_args()

    project = Path(args.project).resolve()
    issue_file = project / "docs/B1-docs" / args.raw_key / "issue.md"
    if not issue_file.is_file():
        print(f"[phase-gate] B1 issue not found: {issue_file.relative_to(project)}",
              file=sys.stderr)
        return 1
    phase = read_phase(issue_file)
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
