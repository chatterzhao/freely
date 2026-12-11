"""ACP handshake fail-closed + owner-lane handoff (raw-20261211T100443Z).

Split out of acp-bridge.py to keep that runtime entry under its 1000-line
budget. Contains only helpers that do not own bridge state; ``fail_closed``
operates on the bridge instance passed by the caller.
"""
from __future__ import annotations

import datetime
import json
import os
import subprocess
import sys
import time

_META = os.environ.get(
    "FREELY_ACP_IMPL_METADATA",
    os.path.join(os.path.dirname(__file__), "..", "..", ".freely", "run", "acp-impl-meta.jsonl"),
)


def record_acp_impl(impl, reason="", fallback_to="", unavailable=False,
                    call_failure=False, error_code=""):
    """acp_impl observability (raw-20261104T080145Z + raw-20261211T100443Z)."""
    rec = {"acp_impl": impl, "reason": reason, "fallback_to": fallback_to,
           "unavailable": unavailable, "call_failure": call_failure, "error_code": error_code}
    try:
        os.makedirs(os.path.dirname(_META), exist_ok=True)
        with open(_META, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
    except OSError:
        pass
    print("[acp-bridge] " + json.dumps({"event": "acp_impl", **rec}), file=sys.stderr)


def write_owner_lane_handoff(project="", base_tool="", reason="", detail=""):
    """Make the ACP -> owner-lane fallback observable. Never raises."""
    rec = {
        "to": "owner_lane", "from": "acp", "reason": reason,
        "detail": str(detail)[:300], "at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "base_tool": base_tool or "", "project": project or "",
    }
    path = os.environ.get("FREELY_ACP_HANDOFF_LOG", "")
    if not path and project:
        path = os.path.join(project, ".freely", "run", "acp-handoff.jsonl")
    if not path:
        return
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
    except OSError:
        pass


def kill_descendants(parent_pid):
    """Kill a process and all its descendants to prevent orphan leaks."""
    import signal
    try:
        parent = subprocess.run(["pgrep", "-P", str(parent_pid)],
                                capture_output=True, text=True, timeout=5)
        for child_pid in parent.stdout.strip().split():
            if child_pid:
                kill_descendants(int(child_pid))
    except Exception:
        pass
    try:
        os.kill(parent_pid, signal.SIGTERM)
    except OSError:
        pass
    try:
        os.waitpid(parent_pid, os.WNOHANG)
        time.sleep(0.5)
        os.kill(parent_pid, signal.SIGKILL)
    except OSError:
        pass


def fail_closed(bridge, reason, detail=""):
    """Fail closed on ACP handshake failure. Idempotent; no orphan left."""
    if getattr(bridge, "_failed_closed", False):
        return
    bridge._failed_closed = True
    bridge.running = False
    proc = bridge.server_proc
    if proc is not None:
        try:
            if proc.stdin:
                proc.stdin.close()
        except OSError:
            pass
        try:
            kill_descendants(proc.pid)
        except Exception:
            pass
        try:
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(timeout=2)
                except Exception:
                    proc.kill()
        except OSError:
            pass
    bridge.server_proc = None
    reader = getattr(bridge, "_stdout_reader", None)
    if reader is not None:
        try:
            reader.close()
        except (OSError, ValueError):
            pass
    fd = getattr(bridge, "_stdout_master_fd", None)
    if fd is not None:
        try:
            os.close(fd)
        except OSError:
            pass
    bridge._stdout_reader = None
    bridge._stdout_master_fd = None
    import hashlib
    short = hashlib.sha256(str(bridge.project).encode()).hexdigest()[:16]
    tool_suffix = f"-{bridge.base_tool}" if getattr(bridge, "base_tool", "") else ""
    for p in (f"/tmp/freely-acp-{short}{tool_suffix}.pid", bridge.socket_path):
        try:
            os.unlink(p)
        except OSError:
            pass
    with bridge.server_lock:
        for req_id, slot in list(bridge.pending.items()):
            slot["event"].set()
            del bridge.pending[req_id]
    msg = f"[ERROR] ACP_HANDSHAKE_FAILED reason={reason} detail={str(detail)[:200]}"
    print(msg, file=sys.stderr)
    bridge.log(msg)
    write_owner_lane_handoff(bridge.project, bridge.base_tool, reason, detail)
    record_acp_impl("legacy", reason, fallback_to="owner_lane",
                    unavailable=True, call_failure=True, error_code="ACP_HANDSHAKE_FAILED")
