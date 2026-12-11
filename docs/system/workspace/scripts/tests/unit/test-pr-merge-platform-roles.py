#!/usr/bin/env python3
"""RED/GREEN for raw-20261211T082251Z.

pr-merge-guarded must read verdicts and close PRs on the authoritative
(primary) platform, not hardcode github / consult the intake platform.
"""
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
MERGE = ROOT / "docs/system/workspace/scripts/worktree/pr-merge-guarded"
ROLES = ROOT / "docs/system/workspace/scripts/runtime/platform-roles.sh"


def main():
    src = MERGE.read_text(encoding="utf-8")
    assert "_PM_PRIMARY_PLATFORM" in src and "_PM_PRIMARY_REMOTE" in src, \
        "no role-derived primary platform/remote"
    assert "close-pr \"${_PM_PRIMARY_PLATFORM" in src, \
        "close-pr still hardcoded to github"
    assert 'git fetch "$_PM_PRIMARY_REMOTE" "$source_branch"' in src, \
        "verdict fallback still hardcoded to github remote"
    assert '"$_PM_PRIMARY_PLATFORM" == "github"' in src, \
        "github-only gh fallback not gated by primary role"
    print("OK_ROLE_AWARE_PR_LIFECYCLE")

    cfg = (ROOT / ".freely/config.toml").read_text(encoding="utf-8")
    for line in cfg.splitlines():
        if line.strip().startswith("FREELY_PRIMARY_PLATFORM"):
            primary = line.split("=", 1)[1].strip().strip('"')
            break
    else:
        primary = ""
    assert primary == "gitee", f"expected gitee primary in this repo, got {primary!r}"
    print("OK_PRIMARY_PLATFORM_RESOLVED")


if __name__ == "__main__":
    main()
