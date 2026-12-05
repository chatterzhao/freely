#!/usr/bin/env python3
"""raw-20261204T124211Z: a multi-issue lane must be able to finish its review.

`pr-review-guarded::_update_issue_phase_state()` resolved the lane's I-*
documents with `find … | head -1`, so only the first one was advanced from
`done_b2_ibm` to `completed` when a review passed. `governance-merge-gate`
refuses to let a `done_b2_ibm` owner carry capability/implementation changes,
so every lane owning more than one I-* could never pass `pr-create-guarded`.

The check extracts the real bash function and runs it against a throwaway
repository; nothing in the project tree is touched.
"""
from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

SRC = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import windows_test_support as wbs  # noqa: E402

GATE = SRC / "docs/system/workspace/scripts/worktree/pr-review-guarded"
KEY = "20261204T124211Z"

OK = 0
BAD = 0


def ok(label: str) -> None:
    global OK
    OK += 1
    print("  [ok] " + label)


def bad(label: str) -> None:
    global BAD
    BAD += 1
    print("  [FAIL] " + label)


def check(cond: bool, label: str) -> None:
    (ok if cond else bad)(label)


def extract_function() -> str:
    text = GATE.read_text(encoding="utf-8")
    start = text.index("_update_issue_phase_state() {")
    end = text.index("\n}\n", start) + len("\n}\n")
    return text[start:end]


def write_issue(path: Path, phase: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "---\nschema_version: '1'\n"
        f"issue_id: {path.stem}\nlocal_id: {path.stem}\nkind: linked\n"
        f"phase_state: {phase}\n---\n\n# {path.stem}\n",
        encoding="utf-8",
    )


def phase_of(path: Path) -> str:
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("phase_state:"):
            return line.split(":", 1)[1].strip()
    return ""


def main() -> int:
    print(f"raw-20261204T124211Z source: {SRC}")
    body = extract_function()
    check("| head -1" not in body,
          "S1 the phase update no longer stops at the first I-* document")
    check("while IFS= read -r" in body and "find " in body,
          "S2 the phase update iterates every matching I-* document")

    with tempfile.TemporaryDirectory(prefix="multi-issue-phase-") as td:
        root = Path(td)
        issues = root / "docs/B2-docs/gate/raw-replica-body-cap" / f"raw-{KEY}" / "issues"
        a = issues / f"I-{KEY}-A.md"
        b = issues / f"I-{KEY}-B.md"
        c = issues / f"I-{KEY}-C.md"
        write_issue(a, "done_b2_ibm")
        write_issue(b, "done_b2_ibm")
        write_issue(c, "in_dev")

        subprocess.run(["git", "init", "-q", "-b", "develop", str(root)], check=False,
                       capture_output=True)
        script = root / "run.sh"
        script.write_text(
            "set -uo pipefail\n"
            f"ROOT_DIR={root.as_posix()}\n"
            f"{body}\n"
            f"_update_issue_phase_state {KEY}\n",
            encoding="utf-8",
        )
        proc = subprocess.run([wbs.bash(), wbs.posix_path(str(script))],
                              capture_output=True, text=True, errors="replace", timeout=120)
        out = proc.stdout + proc.stderr

        check(phase_of(a) == "completed",
              f"B1 the first I-* advances to completed (got {phase_of(a)!r})")
        check(phase_of(b) == "completed",
              f"B2 the second I-* also advances to completed (got {phase_of(b)!r})")
        check(phase_of(c) == "in_dev",
              f"B3 an I-* that is not done_b2_ibm is left alone (got {phase_of(c)!r})")
        check(out.count("Updated phase_state") == 2,
              f"B4 exactly the two done_b2_ibm documents are reported (got {out.count('Updated phase_state')})")

    print(f"SUMMARY: {OK} ok, {BAD} failed")
    return 1 if BAD else 0


if __name__ == "__main__":
    raise SystemExit(main())
