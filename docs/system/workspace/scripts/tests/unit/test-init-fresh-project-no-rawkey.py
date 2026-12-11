#!/usr/bin/env python3
"""RED/GREEN for raw-20261211T154406Z.

A freshly initialised project has no raw_key in its path. tooling-sync's
agent-table binding must skip worker binding (with a diagnostic) instead of
fail-closing init. The worker-launch guard in runtime/freely stays intact —
that one is for actual worktree delegation, not init.
"""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
SYNC = ROOT / "docs/system/workspace/scripts/runtime/lib/tooling-sync.sh"
FREELY = ROOT / "docs/system/workspace/scripts/runtime/freely"


def main() -> None:
    s = SYNC.read_text(encoding="utf-8")

    assert "target worktree has no issue raw_key (fail-closed)" not in s, (
        "init still fail-closes on a fresh project path without raw_key"
    )
    assert "no issue raw_key in target path (fresh project / non-worktree); skipping worker binding" in s, (
        "missing no-raw_key skip branch with diagnostic"
    )
    assert "if [[ -z \"$_worker_raw_key\" ]]; then" in s
    assert "sync_repo_hook_assets_from_source \"$source_project\" \"$target_project\"" in s, (
        "post-binding hook sync must still run on fresh projects"
    )

    # Worker launch (real worktree delegation) must keep its own fail-closed.
    f = FREELY.read_text(encoding="utf-8")
    assert "worker launch: target worktree has no issue raw_key (fail-closed)" in f

    print("OK_INIT_SKIPS_RAWKEY_BINDING")
    print("OK_HOOK_SYNC_PRESERVED")
    print("OK_WORKER_LAUNCH_GUARD_INTACT")


if __name__ == "__main__":
    main()
