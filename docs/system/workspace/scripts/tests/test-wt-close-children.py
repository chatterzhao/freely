#!/usr/bin/env python3
"""AT-001 (raw-20261113T115957Z): wt-close must retire ALL promoted children.

A raw is 1:N (promoted_children) but owns exactly one worktree. Deleting the
worktree therefore requires every child to be terminal, and every completed
child must have its platform replica closed. The previous implementation:
  * looked for children under docs/B1-docs/<I-id>/issue.md (they live in
    docs/B2-docs/**/issues/), so the block was dead code;
  * only read absorbed_into (one child) instead of promoted_children (a list);
  * never checked that children were terminal before deleting the worktree.

This AT extracts the REAL Phase 2.5 block plus the REAL _fm_get /
_close_platform_ids_readonly helpers from the source under test, runs them
against a sandbox project whose adapter records every call, and asserts the
closeout behaviour. Baseline (develop) must fail all three ways.
"""
from __future__ import annotations

import os
import subprocess

import windows_test_support as wbs
import sys
import tempfile
from pathlib import Path

SRC = Path(__file__).resolve().parents[5]
if "--source-dir" in sys.argv:
    SRC = Path(sys.argv[sys.argv.index("--source-dir") + 1]).resolve()
BASE = Path(sys.argv[sys.argv.index("--baseline") + 1]) if "--baseline" in sys.argv else None

WT_CLOSE = "docs/system/workspace/scripts/worktree/wt-close"
KEY = "20261113T115957Z"
CHILD_A = f"I-{KEY}-A"
CHILD_B = f"I-{KEY}-B"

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


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace") if path.is_file() else ""


def fn(text: str, name: str) -> str:
    start = text.find(name + "() {")
    if start < 0:
        return ""
    end = text.find("\n}\n", start)
    return text[start:end + 3] if end > start else ""


def phase25(text: str) -> str:
    start = text.find("# ── Phase 2.5")
    if start < 0:
        return ""
    end = text.find("# ── Phase 3", start)
    return text[start:end] if end > start else ""


def raw_doc(children: list[str]) -> str:
    body = "\n".join("  - " + c for c in children)
    return f"""---
schema_version: '1'
local_id: raw-{KEY}
kind: raw
phase_state: absorbed
absorbed_into: {CHILD_A}
platform_ids:
  github:
    issue_id: '9000'
platform_state: closed
promoted_children:
{body}
---

# raw fixture
"""


def child_doc(cid: str, phase: str, platform_state: str) -> str:
    ps_line = f"platform_state: {platform_state}\n" if platform_state else ""
    return f"""---
schema_version: '1'
issue_id: {cid}
kind: linked
status: completed
phase_state: {phase}
promoted_from: raw-{KEY}
platform_ids:
  github:
    issue_id: '9001'
  gitee:
    issue_id: 'IKTEST1'
{ps_line}pre_tests_path: docs/B2-docs/x/y/raw-{KEY}/verification/pre-tests.md
verification_artifact_dir: docs/B2-docs/x/y/raw-{KEY}/code-reviews
---

# {cid} fixture
"""


# verify-local-id is a READ (the platform-truth gate); close-* are WRITES.
# The log counts writes only, so "zero platform writes" stays meaningful while
# the read is still observable through ADAPTER_READ_LOG.
ADAPTER = (
    "import sys, json, os\n"
    "cmd = sys.argv[1]\n"
    "if cmd == 'verify-local-id':\n"
    "    with open(os.environ['ADAPTER_READ_LOG'], 'a') as f: f.write(sys.argv[2] + '\\n')\n"
    "    reps = {'github': [{'issue_id': '4694', 'title': sys.argv[2] + ': duplicate'}]} if os.environ.get('ADAPTER_OPEN') == '1' else {}\n"
    "    print(json.dumps({'ok': True, 'local_id': sys.argv[2], 'replicas': reps, 'open_count': sum(len(v) for v in reps.values()), 'degraded': []}))\n"
    "    sys.exit(3 if reps else 0)\n"
    "with open(os.environ['ADAPTER_LOG'], 'a') as f: f.write(cmd + '\\n')\n"
    "print(json.dumps({'github': {'status': 'closed'}, 'gitee': {'status': 'closed'}}))\n"
    "sys.exit(0)\n"
)


def run(source: Path, child_a_phase="completed", child_b_phase="completed",
        child_a_state="closed", child_b_state="closed", dry=False, skip=False,
        open_replica=False) -> tuple:
    text = read(source / WT_CLOSE)
    fmg, closeh, block = fn(text, "_fm_get"), fn(text, "_close_platform_ids_readonly"), phase25(text)
    openrep = fn(text, "_local_id_open_replicas")
    if not fmg or not closeh or not block or not openrep:
        return subprocess.CompletedProcess([], 99, "", "helpers/block not found"), 0
    with tempfile.TemporaryDirectory(prefix="at-children-") as td:
        root = Path(td)
        raw_dir = root / "docs/B1-docs" / f"raw-{KEY}"
        raw_dir.mkdir(parents=True)
        (raw_dir / "issue.md").write_text(raw_doc([CHILD_A, CHILD_B]), encoding="utf-8")
        for cid, phase, state in ((CHILD_A, child_a_phase, child_a_state),
                                  (CHILD_B, child_b_phase, child_b_state)):
            d = root / "docs/B2-docs/epic/story" / f"raw-{KEY}" / "issues"
            d.mkdir(parents=True, exist_ok=True)
            (d / f"{cid}.md").write_text(child_doc(cid, phase, state), encoding="utf-8")
        sync_dir = root / "docs/system/workspace/scripts/sync"
        sync_dir.mkdir(parents=True)
        (sync_dir / "platform-adapter.py").write_text(ADAPTER, encoding="utf-8")
        log = root / "adapter.log"
        read_log = root / "adapter-read.log"
        probe = root / "probe.sh"
        probe.write_text(
            "set -uo pipefail\n"
            + fmg + "\n" + closeh + "\n" + openrep + "\n"
            + "_dry() { printf '[DRY-RUN] %s\\n' \"$*\"; }\n"
            + f"PROJECT_ROOT='{wbs.posix_path(str(root))}'\n"
            + f"issue_file='{wbs.posix_path(str(raw_dir / 'issue.md'))}'\n"
            + f"wt_path='{wbs.posix_path(str(root / 'fake-wt'))}'\n"
            + "FORCE=false\n"
            + f"_raw_key='{KEY}'\n"
            + f"DRY_RUN={'true' if dry else 'false'}\n"
            + f"SKIP_PLATFORM={'true' if skip else 'false'}\n"
            + block,
            encoding="utf-8",
        )
        env = dict(os.environ, ADAPTER_LOG=str(log), ADAPTER_READ_LOG=str(read_log))
        if open_replica:
            env["ADAPTER_OPEN"] = "1"
        proc = subprocess.run([wbs.bash(), wbs.posix_path(str(probe))], capture_output=True, text=True, errors="replace",
                              timeout=120, env=env, cwd=str(root))
        calls = len([x for x in read(log).splitlines() if x.strip()])
        return proc, calls


def static_checks() -> None:
    print("=== STATIC: the block uses promoted_children and B2 paths ===")
    text = read(SRC / WT_CLOSE)
    block = phase25(text)
    check(bool(block), "S1 Phase 2.5 block exists")
    check("promoted_children" in block, "S2 block reads promoted_children")
    check("absorbed_into" in block, "S3 block keeps absorbed_into as a fallback")
    check("docs/B2-docs" in block, "S4 block resolves children under docs/B2-docs")
    check("wt_path/docs/B1-docs" not in block and "PROJECT_ROOT/docs/B1-docs" not in block,
          "S5 block no longer builds the old docs/B1-docs path")
    check('completed) ;;' in block and "dropped" not in block,
          "S6 linked terminal phase is completed only (raw's dropped is not reused)")
    check("freely issue-sync --project" in block and "batch" in block,
          "S7 the block points at issue-sync batch as the single platform writer")
    check("_close_platform_ids_readonly" not in block,
          "S8 wt-close performs NO platform write for children")
    check('"$_wt_cstate" == "closed"' in block,
          "S9 the pre-check requires platform_state == closed")


def behaviour_checks() -> None:
    print("=== BEHAVIOUR: read-only pre-check ===")
    p, calls = run(SRC)
    check(p.returncode == 0 and calls == 0,
          f"B1 completed+closed children let wt-close proceed (rc={p.returncode}, calls={calls})")

    p, calls = run(SRC, child_b_phase="in_dev")
    check(p.returncode != 0 and CHILD_B in (p.stdout + p.stderr) and calls == 0,
          "B2 an unfinished child blocks the closeout, zero platform writes")

    p, calls = run(SRC, child_b_state="open")
    check(p.returncode != 0 and CHILD_B in (p.stdout + p.stderr) and calls == 0,
          "B3 an unclosed child blocks the closeout, zero platform writes")

    p, calls = run(SRC, child_b_state="")
    check(p.returncode != 0 and calls == 0,
          "B4 a missing platform_state counts as unclosed")

    p, calls = run(SRC, child_b_state="open", skip=True)
    check(p.returncode == 0 and calls == 0,
          "B5 --skip-platform skips the platform check")

    p, calls = run(SRC, child_b_phase="in_dev", skip=True)
    check(p.returncode != 0 and calls == 0,
          "B6 --skip-platform still requires terminal phase")

    p, calls = run(SRC, open_replica=True)
    check(p.returncode != 0 and "4694" in (p.stdout + p.stderr) and calls == 0,
          "B8 an OPEN replica on the platform blocks even though platform_state says closed")

    p, calls = run(SRC, dry=True)
    check(p.returncode == 0 and calls == 0,
          "B7 dry-run performs the same read-only check")


def baseline_checks() -> None:
    if BASE is None:
        return
    print("=== BASELINE CONTROL: develop block ===")
    base_text = read(BASE / WT_CLOSE)
    check("_close_platform_ids_readonly" in phase25(base_text),
          "R1 develop closes children itself instead of only checking (RED is real)")
    p, calls = run(BASE, child_b_state="open")
    check(calls > 0,
          "R2 develop really writes the platform for an unclosed child")


def main() -> None:
    print("AT-001 source: " + str(SRC))
    static_checks()
    behaviour_checks()
    baseline_checks()
    print("SUMMARY: " + str(OK) + " ok, " + str(BAD) + " failed")
    sys.exit(1 if BAD else 0)


if __name__ == "__main__":
    main()
