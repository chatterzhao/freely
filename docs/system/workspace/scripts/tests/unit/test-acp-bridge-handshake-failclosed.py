#!/usr/bin/env python3
"""RED/GREEN regression for raw-20261211T100443Z.

An ACP binary that never answers the initialize handshake must make
`acp-bridge.py start --foreground` fail closed quickly (configurable hard
timeout), leave no orphan child, no pid file, no socket, emit a structured
diagnostic, and write an owner-lane handoff record.

Before the fix: the initialize wait had a fixed 30s timeout with no cleanup,
so the command hung and left the fake binary alive -> this test fails.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
BRIDGE = ROOT / "docs/system/workspace/scripts/runtime/acp-bridge.py"
# RED fails fast; GREEN (2s handshake timeout) finishes well under this.
WALL_LIMIT_SECS = 12


def _kill_fake_children(fake: Path) -> None:
    """Best-effort cleanup of fake ACP processes left by a pre-fix run."""
    try:
        out = subprocess.run(
            ["ps", "-eo", "pid=,args="], capture_output=True, text=True, timeout=5
        ).stdout
    except Exception:
        return
    for line in out.splitlines():
        if str(fake) in line:
            pid = line.strip().split(None, 1)[0]
            try:
                os.kill(int(pid), 9)
            except (OSError, ValueError):
                pass


def main() -> None:
    tmp = Path(tempfile.mkdtemp(prefix="acp-bridge-handshake-case-"))
    fake = tmp / "fake-acp.sh"
    fake.write_text("#!/bin/sh\nwhile :; do sleep 1; done\n", encoding="utf-8")
    fake.chmod(0o755)
    handoff = tmp / "handoff.jsonl"
    env = dict(os.environ)
    env["FREELY_ACP_HANDSHAKE_TIMEOUT"] = "2"
    env["FREELY_ACP_IMPL_METADATA"] = str(tmp / "meta.jsonl")
    env["FREELY_ACP_HANDOFF_LOG"] = str(handoff)
    t0 = time.time()
    try:
        p = subprocess.run(
            [sys.executable, str(BRIDGE), "start", "--project", str(tmp),
             "--base-tool", "fake", "--acp-bin", str(fake), "--foreground"],
            cwd=str(tmp), env=env, capture_output=True, text=True,
            timeout=WALL_LIMIT_SECS,
        )
        elapsed = time.time() - t0
        out = p.stdout + p.stderr
        rc = p.returncode
    except subprocess.TimeoutExpired:
        _kill_fake_children(fake)
        raise AssertionError(
            f"acp-bridge start HUNG >= {WALL_LIMIT_SECS}s (raw-20261211T100443Z)"
        )
    finally:
        _kill_fake_children(fake)

    assert elapsed < WALL_LIMIT_SECS, f"did not fail fast: {elapsed:.1f}s"
    assert rc != 0, f"handshake failure must be non-zero, got rc={rc}: {out[-600:]}"
    assert "ACP_HANDSHAKE_FAILED" in out, "no structured diagnostic: " + out[-800:]

    import hashlib
    short = hashlib.sha256(str(tmp).encode()).hexdigest()[:16]
    tracked = [f"/tmp/freely-acp-{short}-fake.pid", f"/tmp/freely-acp-{short}-fake.sock"]
    leftovers = [p for p in tracked if os.path.exists(p)] + list(tmp.rglob("*.pid")) + list(tmp.rglob("*.sock"))
    assert not leftovers, f"left stale pid/socket files: {leftovers}"

    alive = False
    try:
        ps = subprocess.run(["ps", "-eo", "args="], capture_output=True, text=True, timeout=5).stdout
        alive = str(fake) in ps
    except Exception:
        pass
    assert not alive, "orphan fake ACP process survived handshake failure"

    assert handoff.exists(), "no owner-lane handoff record written"
    records = [json.loads(ln) for ln in handoff.read_text(encoding="utf-8").splitlines() if ln.strip()]
    assert any(r.get("to") == "owner_lane" for r in records), \
        f"handoff record missing to=owner_lane: {records}"

    print("OK_FAST_FAIL")
    print("OK_NO_ORPHAN")
    print("OK_DIAGNOSTIC")
    print("OK_OWNER_LANE_HANDOFF")


if __name__ == "__main__":
    main()
