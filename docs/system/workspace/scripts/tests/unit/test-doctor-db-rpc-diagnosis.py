#!/usr/bin/env python3
"""RED/GREEN for raw-20261211T102209Z.

doctor and the agent-table fail-closed guidance must distinguish a missing DB
RPC daemon from a missing agent-table slot. When the socket is absent they must
say "start daemon first" instead of blaming an already-correct agent-table.
"""
from __future__ import annotations

from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[6]
FREELY = ROOT / "docs/system/workspace/scripts/runtime/freely"


def main() -> None:
    s = FREELY.read_text(encoding="utf-8")
    assert "_db_rpc_socket_for_project()" in s
    assert "db_rpc_socket: MISSING" in s
    assert "ACP delegation unavailable; run 'freely daemon start" in s
    assert "根因：DB RPC daemon 未运行" in s
    assert "修复：先运行 'freely daemon start" in s
    # The old misleading guidance must remain, but only as the else-branch
    # (socket present): do not delete real slot guidance.
    assert "配置 manager/worker/reviewer 的 AI slot" in s

    # Functional: dogfood project has no DB daemon in this sandbox.
    dogfood = ROOT.parent / "dogfood-freely"
    if dogfood.is_dir():
        p = subprocess.run(
            [str(ROOT / "bin/freely"), "doctor", "--project", str(dogfood)],
            capture_output=True, text=True, timeout=60,
        )
        out = p.stdout + p.stderr
        if "db_rpc_socket: MISSING" in out:
            assert "freely daemon start" in out

    print("OK_DB_SOCKET_HELPER")
    print("OK_DOCTOR_MISSING_SOCKET_DIAGNOSIS")
    print("OK_FAIL_CLOSED_ACTIONABLE_GUIDANCE")


if __name__ == "__main__":
    main()
