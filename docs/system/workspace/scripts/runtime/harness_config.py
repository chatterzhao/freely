#!/usr/bin/env python3
"""Role-level harness configuration: validate and atomically apply {role}_slot."""
from __future__ import annotations

import importlib.util
import json
import os
import re
import shutil
import sys
import time
import tomllib
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[5]
REGISTRY_PATH = REPO_ROOT / "docs" / "system" / "workspace" / "tools" / "tool-registry.toml"
_QUERY_PATH = Path(__file__).resolve().parent / "tool-registry-query.py"
REQUIREMENTS = {
    "manager": ["resume", "tools", "skills"],
    "worker": ["session_new", "tools", "skills"],
    "reviewer": ["resume", "tools", "skills"],
}


def _toml(path: Path) -> dict:
    try:
        with path.open("rb") as fh:
            return tomllib.load(fh)
    except Exception:
        return {}


def _registry(project: str | Path | None = None) -> dict:
    """Effective registry: the same assembly the runtime uses.

    Resolving through tool-registry-query.py keeps validators and runtime from
    disagreeing about overlay tools. The explicit ``project`` is forwarded so
    validate/apply resolve the same project overlay regardless of cwd.
    Anything unreadable falls back to the system registry alone.
    """
    try:
        spec = importlib.util.spec_from_file_location("tool_registry_query", _QUERY_PATH)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module._resolve_registry(
            str(REGISTRY_PATH), project=str(project) if project else None
        )
    except Exception:
        return _toml(REGISTRY_PATH)


def _tool(slot: str, registry: dict) -> str:
    # raw-20261209T080757Z: longest registered prefix (incl. aliases), shared
    # with the runtime wrapper and query CLI.
    _runtime_dir = str(Path(__file__).resolve().parent)
    if _runtime_dir not in sys.path:
        sys.path.insert(0, _runtime_dir)
    from slot_base_tool import resolve_base_tool
    return resolve_base_tool(slot, registry)


def _roles(project: Path) -> list[dict]:
    table = _toml(project / ".freely" / "agent-table.toml")
    out = []
    for row in table.get("agents", []) or []:
        if not isinstance(row, dict):
            continue
        role = str(row.get("role", "")).strip()
        slot = str(row.get(f"{role}_slot", "")).strip()
        if role and slot:
            out.append({"role": role, "slot": slot, "id": str(row.get(f"{role}_id", ""))})
    return out


def fork_mode_for(tool: str, entry: dict, kinds: set[str]) -> str:
    """Resolve fork capability from registry declarations (raw-20261209T080904Z).

    `session.fork_mode` is the explicit override (used to record empirically
    known degraded paths). Otherwise `session.supports_fork` plus a `fork`
    launch kind yields `native`; a tool without either is `unsupported`.
    """
    session = entry.get("session") if isinstance(entry.get("session"), dict) else {}
    declared = str(session.get("fork_mode", "")).strip().lower()
    if declared in ("native", "degraded", "unsupported"):
        return declared
    if session.get("supports_fork") is False or "fork" not in kinds:
        return "unsupported"
    return "native"


def _capabilities(tool: str, registry: dict) -> dict:
    entry = registry.get(tool, {}) if isinstance(registry.get(tool), dict) else {}
    if not entry:
        return {}
    acp = entry.get("acp") if isinstance(entry.get("acp"), dict) else {}
    adapters = entry.get("adapters") if isinstance(entry.get("adapters"), dict) else {}
    launch = str(adapters.get("launch_kinds", {}).get("acp", "")) if isinstance(adapters.get("launch_kinds"), dict) else ""
    kinds = {x.strip() for x in launch.split(",") if x.strip()}
    fork = fork_mode_for(tool, entry, kinds)
    # raw-20261211T142429Z: same capability truth as harness_status. A tool
    # whose ACP binary cannot complete the bridge handshake is unsupported in
    # BOTH models — otherwise harness_select validate reports satisfied while
    # harness-status reports unsatisfied (second-semantics split).
    if acp.get("handshake_supported") is False:
        return {"session_new": "unsupported", "resume": "unsupported",
                "fork": "unsupported", "acp_handshake": False,
                "tools": True, "skills": True, "usage": "unknown",
                "cache": "unknown", "mcp": "unknown"}
    return {"session_new": "fresh" in kinds, "resume": "resume" in kinds, "fork": fork,
            "acp_handshake": True,
            "tools": True, "skills": True, "usage": "unknown", "cache": "unknown", "mcp": "unknown"}


def _health(project: Path, tool: str, registry: dict) -> dict:
    config = _toml(project / ".freely" / "config.toml")
    key = f"FREELY_ACP_{tool.upper()}_BIN"
    configured = str(config.get(key, "") or "").strip()
    entry = registry.get(tool, {}) if isinstance(registry.get(tool), dict) else {}
    binary_name = str((entry.get("acp") or {}).get("binary") or tool)
    binary = configured or shutil.which(binary_name) or ""
    ok = bool(binary and os.path.isfile(binary) and os.access(binary, os.X_OK))
    return {"ok": ok, "binary": binary or None, "acp": bool(entry.get("acp")), "error": None if ok else "binary missing"}


def validate(project: str | Path, role: str, slot: str) -> dict:
    project = Path(project)
    registry = _registry(project)
    role = str(role or "").strip()
    slot = str(slot or "").strip()
    errors = []
    if role not in REQUIREMENTS:
        errors.append(f"unknown role: {role}")
    if not slot:
        errors.append("slot required")
    row = next((r for r in _roles(project) if r["role"] == role), None)
    if not row:
        errors.append(f"role not configured: {role}")
    tool = _tool(slot, registry) if slot else ""
    caps = _capabilities(tool, registry) if tool else {}
    health = _health(project, tool, registry) if tool else {"ok": False, "binary": None, "acp": False, "error": "tool unknown"}
    if tool and not caps:
        errors.append(f"unknown tool: {tool}")
    if not health.get("acp"):
        errors.append(f"tool has no ACP adapter: {tool}")
    if not health.get("ok"):
        errors.append(f"binary missing: {tool}")
    required = REQUIREMENTS.get(role, [])
    satisfied = True
    degraded = []
    for cap in required:
        value = caps.get(cap)
        if value in (True, "native"):
            continue
        if value == "degraded":
            degraded.append(cap)
            continue
        satisfied = False
        errors.append(f"missing required capability: {cap}")
    for cap, value in caps.items():
        if value == "degraded" and cap not in degraded:
            degraded.append(cap)
    return {"ok": not errors, "role": role, "slot": slot, "tool": tool,
            "capabilities": caps, "health": health, "requirements": required,
            "satisfied": satisfied, "degraded": degraded, "errors": errors}


def apply(project: str | Path, role: str, slot: str) -> dict:
    project = Path(project)
    result = validate(project, role, slot)
    if not result["ok"]:
        return {**result, "applied": False}
    path = project / ".freely" / "agent-table.toml"
    before = path.read_text(encoding="utf-8")
    pattern = re.compile(rf'^(\s*{re.escape(role)}_slot\s*=\s*)["\'][^"\']*["\']', re.MULTILINE)
    if not pattern.search(before):
        return {**result, "ok": False, "applied": False, "errors": result["errors"] + ["slot line not found"]}
    after = pattern.sub(lambda m: f'{m.group(1)}"{slot}"', before, count=1)
    backup = path.with_name(f"agent-table.toml.bak-{int(time.time())}")
    backup.write_text(before, encoding="utf-8")
    tmp = path.with_suffix(".toml.tmp")
    tmp.write_text(after, encoding="utf-8")
    tmp.replace(path)
    reread = validate(project, role, slot)
    audit_id = f"HC-{int(time.time() * 1000)}"
    audit = project / ".freely" / "run" / "harness-config-audit.jsonl"
    audit.parent.mkdir(parents=True, exist_ok=True)
    with audit.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps({"audit_id": audit_id, "role": role, "slot": slot, "tool": result["tool"], "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}) + "\n")
    return {**reread, "ok": reread["ok"], "applied": reread["ok"], "audit_id": audit_id,
            "diff": {f"{role}_slot": [result["slot"], slot]}, "requires_restart": [role],
            "backup": str(backup)}
