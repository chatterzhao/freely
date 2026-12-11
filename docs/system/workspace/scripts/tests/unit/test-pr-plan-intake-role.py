#!/usr/bin/env python3
"""RED/GREEN for raw-20261211T144856Z: PR plan must respect platform roles.

With gitee as primary and github as issue-intake (push disabled), an intake
observation failure must NOT block the plan; only the primary is a code
distribution platform that must reach equality + PR.
"""
from __future__ import annotations

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
LC = ROOT / "docs/system/workspace/scripts/sync/pr_lifecycle.py"

spec = importlib.util.spec_from_file_location("pr_lifecycle_under_test", LC)
lc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lc)


def main() -> None:
    observations = {
        "gitee": {"branch_state": "equal", "local_head": "abc", "remote_head": "abc"},
        "github": {"branch_state": "error", "error": "fetch timed out"},
    }

    # Legacy mode (no roles) still requires every platform — unchanged.
    legacy = lc.plan_platform_updates(
        configured_platforms=["gitee", "github"], observations=observations)
    assert legacy["safe_to_execute"] is False

    # Role-aware: primary only. Intake failure is observed but never gates.
    plan = lc.plan_platform_updates(
        configured_platforms=["gitee", "github"],
        observations=observations,
        primary_platform="gitee",
        intake_platforms=["github"],
    )
    assert plan["safe_to_execute"] is True, f"intake failure blocked plan: {plan}"
    actions = {a["platform"] for a in plan["actions"]}
    assert actions == {"gitee"}, f"intake platform got a code action: {actions}"
    assert plan["platforms"]["github"].get("role") == "intake", "intake role not annotated"
    assert plan["platforms"]["github"].get("action") == "observe_only"

    # A primary failure must still block, even when intake is healthy.
    bad_primary = lc.plan_platform_updates(
        configured_platforms=["gitee", "github"],
        observations={
            "gitee": {"branch_state": "error", "error": "gitee down"},
            "github": {"branch_state": "equal"},
        },
        primary_platform="gitee",
        intake_platforms=["github"],
    )
    assert bad_primary["safe_to_execute"] is False

    print("OK_LEGACY_UNCHANGED")
    print("OK_INTAKE_NOT_BLOCKING")
    print("OK_PRIMARY_STILL_GATES")


if __name__ == "__main__":
    main()
