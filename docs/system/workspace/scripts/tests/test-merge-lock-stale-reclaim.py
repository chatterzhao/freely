#!/usr/bin/env python3
"""Regression: merge-lock liveness must be cross-platform reliable (CP-004).

raw-20261209T084530Z: `acquire_merge_lock()` used bare `kill -0`, which on
Windows/Git-Bash (MSYS) reports a dead pid as alive. The stale-lock reclaim
branch was therefore unreachable and every later merge queued until timeout.

This test pins two things:
  1. behavior: `_merge_lock_pid_alive` rejects a dead pid and accepts a live one;
  2. static contract: the lock path uses `ps -p`, not bare `kill -0` as its only
     liveness probe, and the stale reclaim writes an audit log.
"""
from __future__ import annotations

import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
GUARD = ROOT / "docs/system/workspace/scripts/worktree/pr-merge-guarded"
PROJECTION = ROOT / "docs/system/workspace/scripts/worktree/projection-gate.sh"

failures: list[str] = []


def check(name: str, ok: bool, detail: str = "") -> None:
    if ok:
        print(f"PASS: {name}")
    else:
        print(f"FAIL: {name}{(' — ' + detail) if detail else ''}")
        failures.append(name)


def extract_function(text: str, name: str) -> str:
    m = re.search(rf"^{re.escape(name)}\(\)\s*\{{.*?^\}}", text, re.M | re.S)
    return m.group(0) if m else ""


def run_alive(func_src: str, pid: int) -> int:
    with tempfile.TemporaryDirectory(prefix="freely-lock-alive-") as td:
        script = Path(td) / "probe.sh"
        script.write_text(
            "#!/usr/bin/env bash\nset -euo pipefail\n"
            + func_src
            + '\n_merge_lock_pid_alive "$1"\n',
            encoding="utf-8",
        )
        proc = subprocess.run(
            ["bash", str(script), str(pid)],
            capture_output=True,
            text=True,
            errors="replace",
        )
        return proc.returncode


def main() -> int:
    text = GUARD.read_text(encoding="utf-8")
    func_src = extract_function(text, "_merge_lock_pid_alive")
    check("pr-merge-guarded defines _merge_lock_pid_alive", bool(func_src))

    if func_src:
        check("liveness probe consults ps -p", "ps -p" in func_src, func_src[:200])

        dead = subprocess.Popen(["true"])
        dead.wait()
        check(
            "dead pid is reported not alive",
            run_alive(func_src, dead.pid) != 0,
            f"dead pid {dead.pid} was reported alive",
        )

        live = subprocess.Popen(["sleep", "30"])
        try:
            time.sleep(0.1)
            check(
                "live pid is reported alive",
                run_alive(func_src, live.pid) == 0,
                f"live pid {live.pid} was reported dead",
            )
        finally:
            live.kill()
            live.wait()

    acquire = re.search(
        r"^acquire_merge_lock\(\)\s*\{.*?^cleanup_merge_residue\(\)\s*\{",
        text,
        re.M | re.S,
    )
    check("acquire_merge_lock block is present", bool(acquire))
    if acquire:
        block = acquire.group(0)
        check("lock path calls the portable liveness helper",
              "_merge_lock_pid_alive" in block)
        check("lock path does not use bare kill -0 on the lock pid",
              'kill -0 "$lock_pid"' not in block)

    check("stale reclaim helper exists", "_reclaim_stale_merge_lock" in text)
    check("stale reclaim writes an audit log",
          "freely-merge-lock-audit.log" in text)

    projection = PROJECTION.read_text(encoding="utf-8")
    release = extract_function(projection, "release_merge_lock")
    check("release_merge_lock removes lock metadata",
          bool(release) and ("started_at" in release or "rm -rf" in release),
          release[:200])

    if failures:
        print(f"\n{len(failures)} check(s) failed")
        return 1
    print("\nAll merge-lock stale-reclaim checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
