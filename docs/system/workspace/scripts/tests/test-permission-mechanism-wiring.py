#!/usr/bin/env python3
"""Pre-tests for raw-20261209T080723Z: permission.mechanism wiring + dead field removal."""
import argparse
import importlib.util
import os
import subprocess
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "..", ".."))
RUNTIME = os.path.join(ROOT, "docs", "system", "workspace", "scripts", "runtime")
BRIDGE = os.path.join(RUNTIME, "acp-bridge.py")
QUERY = os.path.join(RUNTIME, "tool-registry-query.py")
REGISTRY = os.path.join(ROOT, "docs", "system", "workspace", "tools", "tool-registry.toml")
EXAMPLE = os.path.join(ROOT, "docs", "system", "workspace", "tools", "tool-registry.toml.example")
FREELY_SCRIPT = os.path.join(RUNTIME, "freely")

results = []


def check(at, name, fn):
    try:
        fn()
        results.append((at, name, True, ""))
    except Exception as e:  # noqa: BLE001
        results.append((at, name, False, f"{type(e).__name__}: {e}"))


def load_bridge():
    spec = importlib.util.spec_from_file_location("acp_bridge_test", BRIDGE)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def make_bridge(mod, acp_bin="qoder-acp", mechanism=None, project=None):
    kwargs = dict(project=project or tempfile.mkdtemp(), acp_bin=acp_bin,
                  log_file=os.path.join(tempfile.mkdtemp(), "bridge.log"))
    if mechanism is not None:
        kwargs["permission_mechanism"] = mechanism
    bridge = mod.AcpBridge(**kwargs)
    calls = []
    bridge._send_request = lambda method, params, timeout=None: (
        calls.append((method, params)) or (
            {"sessionId": "sid-123"} if method in ("session/new", "session/resume") else {}
        )
    )
    return bridge, calls


def has_set_mode(calls):
    return any(m == "session/set_mode" for m, _ in calls)


def at001():
    # overlay read
    with tempfile.TemporaryDirectory() as d:
        fdir = os.path.join(d, ".freely")
        os.makedirs(fdir)
        with open(os.path.join(fdir, "acp-tool-config.toml"), "w") as f:
            f.write('[qoder.permission]\nmechanism = "session_set_mode"\n')
        env = dict(os.environ, FREELY_PROJECT=d)
        out = subprocess.check_output(
            [sys.executable, QUERY, REGISTRY, "qoder", "permission.mechanism"],
            env=env, text=True).strip()
        assert out == "session_set_mode", f"overlay read got {out!r}"
    mod = load_bridge()
    bridge, calls = make_bridge(mod, acp_bin="/usr/local/bin/qoder-acp",
                                mechanism="session_set_mode")
    bridge.session_new(cwd="/tmp")
    assert has_set_mode(calls), "session/new did not call session/set_mode"


def at002():
    mod = load_bridge()
    bridge, calls = make_bridge(mod, acp_bin="/usr/local/bin/qoder-acp",
                                mechanism="session_set_mode")
    bridge.session_resume("sid-123", cwd="/tmp")
    assert has_set_mode(calls), "session/resume did not call session/set_mode"


def at003():
    mod = load_bridge()
    # mechanism=env_var -> no set_mode
    b1, c1 = make_bridge(mod, acp_bin="/usr/local/bin/qoder-acp", mechanism="env_var")
    b1.session_new(cwd="/tmp")
    assert not has_set_mode(c1), "env_var must not call session/set_mode"
    # no mechanism + claude binary -> fallback calls set_mode
    b2, c2 = make_bridge(mod, acp_bin="claude-agent-acp")
    b2.session_new(cwd="/tmp")
    assert has_set_mode(c2), "legacy claude fallback must call session/set_mode"
    # no mechanism + non-claude binary -> no set_mode
    b3, c3 = make_bridge(mod, acp_bin="/usr/local/bin/qoder-acp")
    b3.session_new(cwd="/tmp")
    assert not has_set_mode(c3), "unknown binary without mechanism must not call set_mode"


def at004():
    with open(REGISTRY) as f:
        reg = f.read()
    assert "bridge_socket_suffix" not in reg, "registry still has bridge_socket_suffix"
    with open(EXAMPLE) as f:
        ex = f.read()
    assert "bridge_socket_suffix" not in ex, "example still has bridge_socket_suffix"
    with open(FREELY_SCRIPT) as f:
        freely = f.read()
    assert "permission.mechanism" in freely, "freely does not read permission.mechanism"
    assert "--permission-mechanism" in freely, "freely does not pass --permission-mechanism"
    with open(BRIDGE) as f:
        bridge_src = f.read()
    assert "should_set_mode" in bridge_src, "bridge has no should_set_mode"
    assert "permission_mechanism" in bridge_src, "bridge has no permission_mechanism"


AT = {"at001": [at001], "at002": [at002], "at003": [at003], "at004": [at004]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only")
    args = ap.parse_args()
    keys = [args.only] if args.only else list(AT)
    for key in keys:
        for fn in AT[key]:
            check(key.upper(), fn.__name__, fn)
    ok = sum(1 for r in results if r[2])
    for at, name, passed, err in results:
        print(f"[{'PASS' if passed else 'FAIL'}] {at} {name} — {err}")
    print(f"SUMMARY: {ok} ok, {len(results) - ok} failed")
    return 0 if ok == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
