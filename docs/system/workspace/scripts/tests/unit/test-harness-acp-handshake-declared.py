#!/usr/bin/env python3
"""RED/GREEN regression for raw-20261211T100443Z (capability honesty).

harness-status must not report `satisfied=true` for a tool whose ACP binary
does not implement the bridge's initialize handshake. The registry declares
this with `acp.handshake_supported`; when false, capabilities must be
`unsupported` so role_requirements() reports satisfied=false.
"""
from __future__ import annotations

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
RUNTIME = ROOT / "docs/system/workspace/scripts/runtime"


def _load(name: str):
    spec = importlib.util.spec_from_file_location(name, RUNTIME / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _decl(handshake: bool | None) -> dict:
    acp = {"binary": "opencode", "args": ["acp"]}
    if handshake is not None:
        acp["handshake_supported"] = handshake
    return {
        "acp": acp,
        "adapters": {"launch_kinds": {"acp": "fresh,resume,fork"}},
        "session": {"supports_resume": True, "supports_fork": True, "fork_mode": "native"},
    }


def main() -> None:
    hs = _load("harness_status")

    # A tool that genuinely speaks the JSON-RPC handshake stays satisfied.
    ok_caps = hs.capabilities_for("claude", _decl(True))
    ok_req = hs.role_requirements({"role": "worker", "capabilities": ok_caps})
    assert ok_req["satisfied"] is True, f"supported tool wrongly degraded: {ok_caps}"

    # opencode/hwdevspace declare handshake_supported=false: capability must be
    # unsupported so harness-status stops reporting a false satisfied=true.
    bad_caps = hs.capabilities_for("opencode", _decl(False))
    bad_req = hs.role_requirements({"role": "worker", "capabilities": bad_caps})
    assert bad_req["satisfied"] is False, f"unsupported tool still satisfied: {bad_caps}"
    for cap in ("session_new", "resume", "fork"):
        assert bad_caps.get(cap) == "unsupported", f"{cap} not marked unsupported: {bad_caps}"
    assert bad_caps.get("acp_handshake") is False, "missing acp_handshake=false marker"

    # Real registry must actually declare handshake_supported for these tools.
    import tomllib
    registry = {}
    with (ROOT / "docs/system/workspace/tools/tool-registry.toml").open("rb") as fh:
        registry = tomllib.load(fh)
    for tool in ("opencode", "hwdevspace"):
        val = registry.get(tool, {}).get("acp", {}).get("handshake_supported")
        assert val is False, f"registry {tool}.acp.handshake_supported != false: {val!r}"

    print("OK_SUPPORTED_SATISFIED")
    print("OK_UNSUPPORTED_DEGRADED")
    print("OK_REGISTRY_DECLARES")


if __name__ == "__main__":
    main()
