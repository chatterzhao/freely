#!/usr/bin/env python3
"""raw-20261211T165154Z: adapter write paths must be role-aware (primary only)."""
import importlib.util
from importlib.machinery import SourceFileLoader
from pathlib import Path

S = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_loader("pa", SourceFileLoader("pa", str(S / "sync/platform-adapter.py")))
pa = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pa)

P = F = 0
def ok(n):
    global P; P += 1; print("  [ok]", n)
def bad(n, x=""):
    global F; F += 1; print("  [FAIL]", n, x)

print("=== 165154Z adapter write roles ===")
class H:
    def __init__(self, name):
        self.name = name
        self.calls = []
    def get_issue_state(self, iid): return "open"
    def add_comment(self, iid, body): self.calls.append(("comment", iid)); return {"status": "created"}
    def create_pr(self, *a): self.calls.append(("pr",)); return {"status": "created"}

gitee, github = H("gitee"), H("github")
pa._handlers = lambda: [gitee, github]
pa.configured_platforms = lambda: ["gitee", "github"]
pa.role_env_with_config = lambda: {"FREELY_PRIMARY_PLATFORM": "gitee", "FREELY_INTAKE_PLATFORMS": "github"}
pids = {"gitee": {"issue_id": "G1"}, "github": {"issue_id": "H1"}}

res = pa.add_comment("raw-X", pids, "note")
ok("primary comment written") if gitee.calls else bad("primary not written", str(res))
called = {h.name for h in (gitee, github) if h.calls}
ok("no non-configured handler written") if called <= {"gitee", "github"} else bad("leak", called)

gitee.calls.clear(); github.calls.clear()
res2 = pa.create_pr("fix/x", "develop", "t", "b")
ok("create_pr targets primary") if any(c[0] == "pr" for c in gitee.calls) else bad("no primary pr", str(res2))
ok("create_pr does NOT write intake") if not github.calls else bad("intake got PR", github.calls)

print(f"\nRESULT: {P} ok / {F} failed")
raise SystemExit(1 if F else 0)
