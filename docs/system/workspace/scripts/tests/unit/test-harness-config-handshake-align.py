#!/usr/bin/env python3
"""RED/GREEN for raw-20261211T142429Z: capability models must agree.

harness_config._capabilities() and harness_status.capabilities_for() are two
consumers of the same registry. When acp.handshake_supported=false, both must
report session_new/resume/fork as unsupported — otherwise harness_select
validate reports satisfied while harness-status reports unsatisfied.
"""
from __future__ import annotations

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
RUNTIME = ROOT / "docs/system/workspace/scripts/runtime"


def _load(name):
    spec = importlib.util.spec_from_file_location(name + "_under_test", RUNTIME / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _entry(handshake):
    return {
        "acp": {"binary": "opencode", "args": ["acp"], "handshake_supported": handshake},
        "adapters": {"launch_kinds": {"acp": "fresh,resume,fork"}},
        "session": {"supports_fork": True, "fork_mode": "native", "supports_resume": True},
    }


def main():
    hc = _load("harness_config")
    hs = _load("harness_status")
    registry = {"opencode": _entry(False)}

    hc_caps = hc._capabilities("opencode", registry)
    hs_caps = hs.capabilities_for("opencode", registry["opencode"])
    for cap in ("session_new", "resume", "fork"):
        assert hc_caps.get(cap) == "unsupported", f"harness_config {cap} not unsupported: {hc_caps}"
        assert hs_caps.get(cap) == "unsupported", f"harness_status {cap} not unsupported: {hs_caps}"
    assert hc_caps.get("acp_handshake") is False

    # Supported tool must remain satisfied in both models.
    ok_registry = {"claude": _entry(True)}
    ok_hc = hc._capabilities("claude", ok_registry)
    ok_hs = hs.capabilities_for("claude", ok_registry["claude"])
    for cap in ("session_new", "resume"):
        assert ok_hc.get(cap) in (True, "native"), f"harness_config {cap} degraded: {ok_hc}"
        assert ok_hs.get(cap) in (True, "native"), f"harness_status {cap} degraded: {ok_hs}"

    # Real registry: hwdevspace must be unsupported in harness_config too.
    import tomllib
    with (ROOT / "docs/system/workspace/tools/tool-registry.toml").open("rb") as fh:
        real = tomllib.load(fh)
    real_caps = hc._capabilities("hwdevspace", real)
    assert real_caps.get("session_new") == "unsupported", f"real hwdevspace not downgraded: {real_caps}"

    print("OK_CONFIG_UNSUPPORTED")
    print("OK_MODELS_AGREE")
    print("OK_SUPPORTED_UNCHANGED")


if __name__ == "__main__":
    main()
