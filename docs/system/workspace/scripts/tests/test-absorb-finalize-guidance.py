#!/usr/bin/env python3
"""AT-001..AT-004: absorption ownership and actionable content_diverged guidance (raw-20261206T064906Z).

Pins the pure diagnostic contract without changing the fail-closed decision:
content_diverged diagnostics must carry executable suggested_command values,
pr-create-guarded must print the decision recipe, and the canonical guidance
chain must name promote-finalize as the single absorption entry point.
"""
from __future__ import annotations

import sys
from pathlib import Path

SRC = Path(__file__).resolve().parents[5]
LIFECYCLE = SRC / "docs/system/workspace/scripts/lifecycle"
if str(LIFECYCLE) not in sys.path:
    sys.path.insert(0, str(LIFECYCLE))

from raw_reconciliation import reconcile  # noqa: E402

OK = 0
BAD = 0
RAW_KEY = "20261206T064906Z"


def check(cond: bool, label: str, detail: str = "") -> None:
    global OK, BAD
    if cond:
        OK += 1
        print("  [ok] " + label)
    else:
        BAD += 1
        print("  [FAIL] " + label + (" — " + detail if detail else ""))


def replica(body: str) -> dict:
    return {
        "raw_key": RAW_KEY,
        "status": "ok",
        "title": "fix: absorption guidance",
        "body": body,
        "state": "open",
        "labels": [],
        "comments": [],
    }


def diverged_diagnostics(local=None):
    base = replica("## 现象\n一致基线")
    other = replica("## 现象\n不同内容")
    return reconcile(
        raw_key=RAW_KEY,
        configured_platforms=["github", "gitee"],
        replicas={"github": base, "gitee": other},
        local=local,
    )


def main() -> int:
    print("AT source: " + str(SRC))

    print("=== AT-001 / AT-002: suggested_command on content_diverged ===")
    platform_receipt = diverged_diagnostics()
    platform_diags = [
        d for d in platform_receipt["diagnostics"]
        if d.get("code") == "content_diverged"
        and d.get("scope") in {"github", "gitee"}
    ]
    check(bool(platform_diags), "platform scope content_diverged present")
    if platform_diags:
        cmd = platform_diags[0].get("suggested_command", "")
        check("issue-sync update" in cmd, "AT-001 platform suggests issue-sync update", repr(cmd))

    local_receipt = diverged_diagnostics(local=replica("## 现象\n本地又不同"))
    local_diags = [
        d for d in local_receipt["diagnostics"]
        if d.get("code") == "content_diverged" and d.get("scope") == "local"
    ]
    check(bool(local_diags), "local scope content_diverged present")
    if local_diags:
        cmd = local_diags[0].get("suggested_command", "")
        check("issue-sync" in cmd and "promote-finalize" in cmd,
              "AT-002 local suggests sync/promote-finalize recovery", repr(cmd))

    print("=== AT-004: decision unchanged ===")
    check(platform_receipt.get("ok") is False, "AT-004 diverged replicas remain not-ok")
    check(platform_receipt.get("decision") == "block", "AT-004 diverged replicas remain block")

    print("=== AT-003: pr-create failure block is actionable ===")
    pr_create = (SRC / "docs/system/workspace/scripts/worktree/pr-create-guarded").read_text(encoding="utf-8")
    check("promote-finalize" in pr_create, "AT-003 pr-create names promote-finalize")
    check("freely issue-sync update" in pr_create, "AT-003 pr-create names issue-sync update")
    check("freely issue-sync close" in pr_create, "AT-003 pr-create names issue-sync close")
    check("若本地 phase_state=absorbed 而平台 issue 仍 open" in pr_create,
          "AT-003 pr-create states absorbed+open criterion")
    check("[PR-CREATE] raw replicas are inconsistent; resolve explicitly, then retry." in pr_create,
          "AT-003 fail-closed block retained")

    print("=== AT-004: canonical guidance covers promote-finalize ===")
    guidance = {
        "workflow SKILL": "docs/system/workspace/skills/freely-workflow-guarded-execution/SKILL.md",
        "B1 SKILL": "docs/system/workspace/skills/freely-doc-B1_IBM-execution/SKILL.md",
        "B2 SKILL": "docs/system/workspace/skills/freely-doc-B2_IBM-execution/SKILL.md",
        "commands": "docs/system/workspace/commands.md",
        "ibm-framework": "docs/system/workspace/ibm-framework.md",
    }
    for label, rel in guidance.items():
        check("promote-finalize" in (SRC / rel).read_text(encoding="utf-8"),
              f"AT-004 {label} names promote-finalize")

    common = (SRC / "docs/system/workspace/scripts/worktree/worktree-common.sh").read_text(encoding="utf-8")
    check("suggested_command" in common and "修复命令" in common,
          "existing suggested_command renderer intact")

    print(f"SUMMARY: {OK} ok, {BAD} failed")
    return 1 if BAD else 0


if __name__ == "__main__":
    raise SystemExit(main())
