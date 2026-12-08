#!/usr/bin/env python3
"""Regression test: ACP review round accounting must apply only to ACP reviews.

Extracts the "Determine session state" round block from pr-review-guarded and runs
it with a stubbed environment.

AT-001 (integration): with `_acp_available=0` (manual) and an existing ROUND=3
session file, the block must NOT advance the round (stays 3), must NOT rewrite the
session file, and must exit 0 (no artificial MAX_ROUNDS escalation).
AT-002 (unit safety): with `_acp_available=1` and ROUND=3 (MAX_ROUNDS=3) the block
must still exit 2 (escalate) — the fix must not weaken ACP escalation.

"--source <path>" lets the RED phase point at the pre-fix baseline.
"""
from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path
import windows_test_support as wbs  # raw-20261207T095011Z: no WSL shim

START = "# Determine session state"
END = "# Build review prompt"


def find_root(start: Path) -> Path:
    for anc in [start] + list(start.parents):
        if (anc / ".git").exists():
            return anc
    return start


ROOT = find_root(Path(__file__).resolve())
DEFAULT_SRC = ROOT / "docs/system/workspace/scripts/worktree/pr-review-guarded"


def source_path() -> Path:
    if "--source" in sys.argv:
        return Path(sys.argv[sys.argv.index("--source") + 1]).resolve()
    return DEFAULT_SRC


def round_block(text: str) -> str:
    i = text.find(START)
    j = text.find(END, i + 1) if i >= 0 else -1
    if i < 0 or j < 0:
        return ""
    return text[i:j]


def run_block(src: Path, acp: int, rounds: int) -> tuple[int, str, str]:
    text = src.read_text(encoding="utf-8", errors="replace")
    block = round_block(text)
    if not block:
        return 99, "", ""
    with tempfile.TemporaryDirectory(prefix="at-round-") as td:
        sf = Path(td) / "review-session.env"
        sf.write_text(f"ROUND={rounds}\nSESSION_ID=\n", encoding="utf-8")
        script = (
            "set -uo pipefail\n"
            f"_acp_available={acp}\n"
            "MAX_ROUNDS=3\n"
            'REVIEWER_SLOT=""\n'
            f"REVIEW_SESSION_FILE='{sf}'\n"
            + block
            + "\nprintf 'FINAL_ROUND=%s\\n' \"$_review_round\"\n"
        )
        sp = Path(td) / "run.sh"
        sp.write_text(script, encoding="utf-8")
        r = subprocess.run(wbs.bash_args(sp), capture_output=True, text=True, timeout=60)
        return r.returncode, (r.stdout or "") + (r.stderr or ""), sf.read_text(encoding="utf-8")


def at001() -> int:
    rc, out, sf = run_block(source_path(), acp=0, rounds=3)
    if rc == 0 and "FINAL_ROUND=3" in out and "ROUND=3" in sf:
        print("PASS at-001: manual review does not advance ACP round")
        return 0
    print(f"FAIL at-001: manual review advanced ACP round and exited {rc}")
    return 1


def at002() -> int:
    rc, out, sf = run_block(source_path(), acp=1, rounds=3)
    if rc == 2:
        print("PASS at-002: ACP over-budget still escalates")
        return 0
    print(f"FAIL at-002: ACP over-budget did not escalate (rc={rc})")
    return 1


CASES = {"at-001": at001, "at-002": at002}


def main() -> int:
    if len(sys.argv) > 1 and sys.argv[1] in ("at-001", "at-002"):
        return CASES[sys.argv[1]]()
    rc = 0
    for n in ("at-001", "at-002"):
        rc |= CASES[n]()
    return 0 if rc == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
