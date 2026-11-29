#!/usr/bin/env python3
"""Single source of truth for the dropped docs-only closeout lane.

Why this module exists (raw-20261129T064402Z / #4768)
-----------------------------------------------------
`dropped` is a governance terminal state: its only legitimate artifact is the
judgment evidence under ``docs/B1-docs/raw-<key>/``.  The rest of the gate
chain was designed for *implementation deliveries* (B2 products, test
evidence, five-phase review signatures, dev↔test consistency), so a dropped
closeout is blocked by checks that measure the wrong dimension.

`phase_gate.py` already encoded the correct policy; this module lifts that
policy into one place so every consumer reads the same verdict instead of
growing its own copy:

  absorbed             -> LANE_ABSORBED            (caller still reconciles)
  dropped + docs only  -> LANE_DROPPED_DOCS_ONLY    (closeout evidence)
  dropped + code path  -> LANE_DENY                 (never carry implementation)
  other                -> LANE_DENY

Dependency to keep in mind
--------------------------
``governance-merge-gate`` keeps its whitelist as a literal tuple.  The two are
bound by ``docs/system/workspace/scripts/tests/unit/t-phase-gate-01.sh``, which
asserts set equality between ``GOVERNANCE_DOC_PREFIXES`` (re-exported by
``phase_gate``) and the prefixes scraped from that literal.  Do not delete that
test: it is the only thing preventing the two copies from drifting.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

#: Governance-doc prefixes a dropped raw may still ship.  Must stay identical
#: to the tuple guarded in governance-merge-gate ("dropped validation" block);
#: t-phase-gate-01.sh fails if the two drift.
GOVERNANCE_DOC_PREFIXES = (
    "docs/B1-docs/",
    "docs/B2-docs/",
    "docs/milestones.md",
    "AGENTS.md",
    "docs/system/workspace/agents/",
)

LANE_ABSORBED = "absorbed"
LANE_DROPPED_DOCS_ONLY = "dropped-docs-only"
LANE_DENY = "deny"

_PHASE_RE = re.compile(r"^phase_state:\s*['\"]?([A-Za-z_]+)['\"]?\s*$", re.M)


def code_paths_among(paths: list[str]) -> list[str]:
    return [p for p in paths if not p.startswith(GOVERNANCE_DOC_PREFIXES)]


def read_phase_state(issue_file: Path | str) -> str:
    """Read phase_state from an issue frontmatter without requiring PyYAML.

    Tolerates bare, single-quoted, double-quoted and trailing-space spellings —
    all four exist in historical documents.
    """
    try:
        text = Path(issue_file).read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""
    if not text.startswith("---"):
        return ""
    end = text.find("\n---", 3)
    if end == -1:
        return ""
    match = _PHASE_RE.search(text[:end])
    return match.group(1) if match else ""


def classify(phase: str, changed_paths: list[str]) -> tuple[str, str]:
    """Return ``(lane, message)``; ``lane == LANE_DENY`` means refuse.

    The message strings are part of the contract: pr-create prints them and
    test-pr-create-dropped-closeout.py asserts on them.
    """
    if phase == "absorbed":
        return LANE_ABSORBED, "phase_state=absorbed ✓"
    if phase == "dropped":
        if not changed_paths:
            return LANE_DENY, (
                "phase_state=dropped but the branch has no changes against base; "
                "nothing to merge."
            )
        code = code_paths_among(changed_paths)
        if code:
            shown = ", ".join(code[:5]) + ("..." if len(code) > 5 else "")
            return LANE_DENY, (
                "phase_state=dropped but the branch carries "
                f"{len(code)} code file(s) beyond governance docs: {shown}\n"
                "dropped means the issue was abandoned WITHOUT code changes. "
                "Use 'absorbed' (with absorbed_into) for implementation work."
            )
        return LANE_DROPPED_DOCS_ONLY, "phase_state=dropped (docs-only closeout) ✓"
    return LANE_DENY, (
        f"phase_state is '{phase or '<empty>'}', not 'absorbed'.\n"
        "The raw issue must be absorbed (implementation) or dropped with a "
        "docs-only closeout before creating a PR."
    )


def main(argv: list[str] | None = None) -> int:
    """CLI: ``dropped_lane.py --raw-key <k> [--project <root>] [--base develop]``.

    Exit 0 when the branch is a closeout lane, 1 otherwise.  Used by shell
    callers that only need the boolean, never the message.
    """
    import argparse

    parser = argparse.ArgumentParser(description="dropped docs-only lane detector")
    parser.add_argument("--project", default=".")
    parser.add_argument("--raw-key", required=True)
    parser.add_argument("--base", default="develop")
    args = parser.parse_args(argv)

    project = Path(args.project).resolve()
    key = args.raw_key if args.raw_key.startswith("raw-") else f"raw-{args.raw_key}"
    phase = read_phase_state(project / "docs" / "B1-docs" / key / "issue.md")
    if phase != "dropped":
        print(f"lane=none phase={phase or '<empty>'}")
        return 1

    import subprocess

    diff = subprocess.run(
        ["git", "-C", str(project), "diff", "--name-only", f"{args.base}...HEAD"],
        capture_output=True, text=True,
    )
    paths = [line.strip() for line in diff.stdout.splitlines() if line.strip()]
    lane, message = classify(phase, paths)
    print(f"lane={lane} {message}")
    return 0 if lane == LANE_DROPPED_DOCS_ONLY else 1


if __name__ == "__main__":
    sys.exit(main())
