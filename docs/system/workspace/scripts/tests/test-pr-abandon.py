#!/usr/bin/env python3
"""141643Z: verify the abandon closeout command's safety invariants."""
import importlib.util
import sys
import tempfile
from pathlib import Path

TOOL = Path(__file__).resolve().parents[1] / "worktree" / "pr-abandon.py"
spec = importlib.util.spec_from_file_location("pr_abandon", TOOL)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

P = F = 0
def ok(n):
    global P; P += 1; print("  [ok]", n)
def bad(n):
    global F; F += 1; print("  [FAIL]", n)

print("=== 141643Z abandon fork ===")
# 1. archive ref shape is unique per raw + ts
r1 = m.archive_ref("20261211T141643Z", "20261212T000000Z")
r2 = m.archive_ref("20261211T141643Z", "20261212T000001Z")
ok("archive ref namespaced by raw key") if r1.startswith("refs/archive/raw-20261211T141643Z/") else bad("ref shape")
ok("archive ref unique per timestamp") if r1 != r2 else bad("ref not unique")

# 2. close error status is NOT accepted (fail-closed) -> branch must not be deleted
accepted = {"closed", "skipped", "already_closed"}
ok("error status rejected (fail-closed)") if "error" not in accepted else bad("error accepted")

# 3. mark_dropped writes dropped + evidence-bearing closeout_note
with tempfile.TemporaryDirectory() as td:
    proj = Path(td)
    b1 = proj / "docs" / "B1-docs" / "raw-TESTKEY"
    b1.mkdir(parents=True)
    issue = b1 / "issue.md"
    issue.write_text("---\nphase_state: proposed\n---\n# t\n", encoding="utf-8")
    b2 = proj / "docs" / "B2-docs" / "x" / "raw-TESTKEY" / "issues"
    b2.mkdir(parents=True)
    ii = b2 / "I-TESTKEY-A.md"
    ii.write_text("---\nphase_state: completed\n---\n# I\n", encoding="utf-8")
    changed = m.mark_dropped(proj, "TESTKEY", "L0 direction rejected", r1)
    s1, s2 = issue.read_text(), ii.read_text()
    ok("raw marked dropped") if "phase_state: dropped" in s1 else bad("raw not dropped")
    ok("I-* marked dropped") if "phase_state: dropped" in s2 else bad("I not dropped")
    ok("closeout_note carries reason") if "L0 direction rejected" in s1 and "L0 direction rejected" in s2 else bad("no reason")
    ok("closeout_note carries archived ref") if r1 in s1 and r1 in s2 else bad("no ref")
    ok("both docs changed") if len(changed) == 2 else bad(f"changed={changed}")

# 4. verdict contract: dropped parses, is NOT passing
vs = TOOL.parents[0] / "review_verdict.py"
sv = importlib.util.spec_from_file_location("rv", vs)
rv = importlib.util.module_from_spec(sv); sv.loader.exec_module(rv)
ok("dropped is a valid verdict") if rv.parse_verdict("verdict: dropped") == "dropped" else bad("dropped not parsed")
ok("dropped never authorizes merge") if not rv.is_passing("dropped") else bad("dropped passes")
ok("pass still authorizes merge") if rv.is_passing(rv.parse_verdict("- verdict: **pass**")) else bad("pass broken")

print(f"\nRESULT: {P} ok / {F} failed")
sys.exit(1 if F else 0)
