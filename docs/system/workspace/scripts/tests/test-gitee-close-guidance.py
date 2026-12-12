#!/usr/bin/env python3
"""raw-20261212T054514Z: gitee close failure keeps raw error + actionable probe."""
import importlib.util
import sys
from importlib.machinery import SourceFileLoader
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
ADAPTER = SCRIPTS / "sync" / "platform-adapter.py"
spec = importlib.util.spec_from_loader("pa", SourceFileLoader("pa", str(ADAPTER)))
pa = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pa)

P = F = 0
def ok(n):
    global P; P += 1; print("  [ok]", n)
def bad(n, x=""):
    global F; F += 1; print("  [FAIL]", n, x)

print("=== 054514Z gitee close guidance ===")
# 1. guidance content
g = pa.gitee_close_guidance("IL28LJ", "HTTP 404 Not Found")
ok("guidance keeps raw error") if "HTTP 404" in g else bad("no raw error")
ok("guidance has all-states list probe") if "list --state ''" in g and "--per-page 100" in g else bad("no list probe")
ok("guidance has get probe") if "get IL28LJ" in g else bad("no get probe")
ok("guidance explains absent case") if "查无此" in g else bad("no absent")
ok("guidance explains closed case") if "state=closed" in g else bad("no closed")

# 2. GiteeHandler.close_issue failure keeps error + guidance
h = pa.GiteeHandler()
class R:
    def __init__(self, rc, out="", err=""):
        self.returncode, self.stdout, self.stderr = rc, out, err
h._run = lambda *a, **k: R(1, "", "PATCH /repos/... failed: HTTP 404: {\"message\":\"404 Not Found\"}")
res = h.close_issue("IL28LJ")
ok("close_issue status=error") if res.get("status") == "error" else bad("status", str(res))
ok("close_issue keeps raw error") if "HTTP 404" in res.get("error", "") else bad("error empty", str(res.get("error")))
ok("close_issue attaches guidance") if "list --state ''" in res.get("guidance", "") else bad("no guidance", str(res.get("guidance")))

# 3. success path unchanged
h._run = lambda *a, **k: R(0, "{}", "")
res2 = h.close_issue("IL28KR")
ok("success returns closed") if res2 == {"status": "closed"} else bad("success", str(res2))
ok("success has no guidance") if "guidance" not in res2 else bad("guidance on success")

# 4. lifecycle renders guidance lines
EFF = SCRIPTS / "lifecycle" / "raw_lifecycle_effects.py"
es = importlib.util.spec_from_loader("eff", SourceFileLoader("eff", str(EFF)))
eff = importlib.util.module_from_spec(es); es.loader.exec_module(eff)
import io, contextlib
buf = io.StringIO()
with contextlib.redirect_stderr(buf):
    eff._report_platform_statuses({"gitee": {"status": "error", "error": "HTTP 404", "guidance": g}})
out = buf.getvalue()
ok("lifecycle prints guidance") if "list --state ''" in out else bad("lifecycle no guidance", out[-300:])

print(f"\nRESULT: {P} ok / {F} failed")
sys.exit(1 if F else 0)
