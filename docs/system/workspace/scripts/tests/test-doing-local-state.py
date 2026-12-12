#!/usr/bin/env python3
"""163827/163835: stable local doing labels + scan read-only merge."""
import datetime as dt
import importlib.util
import sys
import tempfile
from pathlib import Path

MOD = Path(__file__).resolve().parents[1] / "runtime" / "doing_local_state.py"
spec = importlib.util.spec_from_file_location("dls", MOD)
d = importlib.util.module_from_spec(spec)
spec.loader.exec_module(d)

P = F = 0
def ok(n):
    global P; P += 1; print("  [ok]", n)
def bad(n, x=""):
    global F; F += 1; print("  [FAIL]", n, x)

print("=== 163827/163835 doing local state ===")
with tempfile.TemporaryDirectory(prefix="freely-doing-local-") as td:
    proj = Path(td)
    # mark writes stable state with required fields
    r = d.mark(proj, "K1", "agent-A", "claimed by scan", "scan-local")
    got = d.get(proj, "K1")
    ok("mark stores raw_key") if got["raw_key"] == "K1" else bad("raw_key")
    ok("mark stores marked_at") if got.get("marked_at") else bad("marked_at")
    ok("mark stores holder") if got["holder"] == "agent-A" else bad("holder")
    ok("mark stores reason") if got["reason"] == "claimed by scan" else bad("reason")
    ok("mark stores source") if got["source"] == "scan-local" else bad("source")
    # state file is at stable path, independent of scan snapshot
    ok("stable state path") if d.state_path(proj) == proj / ".freely" / "state" / "doing-local.json" else bad("path")
    # scan read-only merge
    scan = {"batches": [{"key": "K1"}, {"key": "K2"}], "summary": {"ready": 2}}
    orig = str(scan)
    d.merge_into_scan(proj, scan)
    ok("labelled batch annotated") if scan["batches"][0].get("local_doing", {}).get("holder") == "agent-A" else bad("annotate")
    ok("unlabelled batch untouched") if "local_doing" not in scan["batches"][1] else bad("leak")
    ok("batches not removed") if len(scan["batches"]) == 2 else bad("batch count")
    ok("summary preserved") if scan["summary"]["ready"] == 2 else bad("summary")
    # merge does not mutate the state file (re-merge is idempotent)
    before = d.state_path(proj).read_text()
    d.merge_into_scan(proj, scan)
    ok("merge is read-only on state") if d.state_path(proj).read_text() == before else bad("state mutated")
    # stale 1h policy
    ok("fresh label not stale") if not d.is_stale(got) else bad("fresh stale")
    old = dict(got); old["marked_at"] = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=2)).isoformat()
    ok("2h-old label stale") if d.is_stale(old) else bad("old not stale")
    ok("missing label not stale") if not d.is_stale(None) else bad("None stale")
    # unmark
    ok("unmark removes") if d.unmark(proj, "K1") and d.get(proj, "K1") is None else bad("unmark")
    ok("unmark absent is safe") if d.unmark(proj, "K1") is False else bad("unmark absent")

print(f"\nRESULT: {P} ok / {F} failed")
sys.exit(1 if F else 0)
