#!/usr/bin/env python3
"""RED/GREEN regression for raw-20261210T140952Z.

SDK importable + v2 entry missing must NOT hard-fail with ACP_SDK_V2_MISSING;
it must fall back to the in-file legacy bridge with an actionable diagnostic.
"""
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]


def _run(acp_bridge_source: Path) -> tuple[int, str]:
    tmp = Path(tempfile.mkdtemp(prefix="acp-bridge-v2-missing-"))
    try:
        shutil.copy2(acp_bridge_source, tmp / "acp-bridge.py")
        runtime = ROOT / "docs/system/workspace/scripts/runtime"
        for name in ("acp_usage.py", "acp_permission.py", "acp_failclosed.py"):
            src = runtime / name
            if src.exists():
                shutil.copy2(src, tmp / name)
        # Fake SDK: `from acp import Agent` succeeds.
        (tmp / "acp.py").write_text("class Agent: pass\n", encoding="utf-8")
        env = dict(os.environ)
        env["FREELY_ACP_IMPL_METADATA"] = str(tmp / "meta.jsonl")
        env["FREELY_ACP_LEGACY_FALLBACK"] = "0"
        env["CLAUDE_CODE_PERMISSION_MODE"] = "default"
        p = subprocess.run(
            [sys.executable, "acp-bridge.py", "--help"],
            cwd=str(tmp), env=env, capture_output=True, text=True, timeout=30,
        )
        return p.returncode, p.stdout + p.stderr
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main() -> None:
    rc, out = _run(ROOT / "docs/system/workspace/scripts/runtime/acp-bridge.py")
    bare_exit = [ln for ln in out.splitlines() if ln.strip() == "ACP_SDK_V2_MISSING"]
    assert not bare_exit, "hard-failed on missing v2 entry (bare SystemExit): " + out[-600:]
    assert "legacy" in out.lower() or "fallback" in out.lower(), \
        "no legacy fallback diagnostic: " + out[-600:]
    assert rc == 0, "bridge exited nonzero without SystemExit: " + out[-600:]
    print("OK_NO_SYSTEMEXIT")
    print("OK_LEGACY_PATH")
    print("OK_DIAGNOSTIC")


if __name__ == "__main__":
    main()
