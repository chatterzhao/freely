#!/usr/bin/env python3
"""raw-20261211T174336Z: gate diff must use merge-base, not a stale base ref.

Under parallel pushes develop advances; a fix branch lagging behind gets
`git diff develop..HEAD` reverse-diff: upstream EDITED files appear as this
branch's changes -> 'dropped but contains code' false blocks. Normalizing to
merge-base(develop, HEAD)..HEAD makes the gate see only this branch's edits.
"""
import argparse
import importlib.util
import subprocess
import sys
import tempfile
from importlib.machinery import SourceFileLoader
from pathlib import Path

GATE = Path(__file__).resolve().parents[1] / "quality" / "governance-merge-gate"
spec = importlib.util.spec_from_loader("gmg", SourceFileLoader("gmg", str(GATE)))
gmg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gmg)

P = F = 0
def ok(n):
    global P; P += 1; print("  [ok]", n)
def bad(n, detail=""):
    global F; F += 1; print("  [FAIL]", n, detail)

print("=== 174336Z gate range merge-base ===")
# static: normalizer exists and main applies it
src = GATE.read_text(encoding="utf-8")
ok("_normalize_range helper present") if "_normalize_range" in src else bad("no normalizer")
ok("main normalizes args.range") if "args.range = _normalize_range" in src else bad("main not wired")

with tempfile.TemporaryDirectory(prefix="freely-range-mb-") as td:
    repo = Path(td)
    def g(*a):
        return subprocess.run(["git", "-c", "user.email=t@t", "-c", "user.name=t", *a],
                              cwd=repo, capture_output=True, text=True)
    g("init", "-q", "-b", "develop")
    # C0: shared file + own file
    (repo / "shared.py").write_text("v0\n")
    (repo / "own.py").write_text("own-v0\n")
    g("add", "-A"); g("commit", "-qm", "C0")
    g("branch", "fix")
    # develop advances: upstream edits shared.py (other sandbox)
    (repo / "shared.py").write_text("v1-upstream\n")
    g("add", "-A"); g("commit", "-qm", "C1-upstream")
    # fix branch: only edits own.py (lagging behind develop)
    g("checkout", "fix")
    (repo / "own.py").write_text("own-v1\n")
    g("add", "-A"); g("commit", "-qm", "C1-fix")

    gmg.ROOT_DIR = str(repo)
    # Baseline behavior (two-dot develop..HEAD): reverse-diff shows shared.py
    raw_paths = gmg.changed_paths_from_args(
        argparse.Namespace(range="develop..HEAD", staged=False))
    # Normalized behavior (merge-base..HEAD): only own.py
    norm = gmg._normalize_range("develop..HEAD")
    ok("normalizer uses merge-base") if norm != "develop..HEAD" and ".." in norm else bad("norm", norm)
    norm_paths = gmg.changed_paths_from_args(
        argparse.Namespace(range=norm, staged=False))
    ok("own.py present (branch's real change)") if "own.py" in norm_paths else bad("own.py missing", str(norm_paths))
    ok("shared.py absent (upstream edit not mis-attributed)") if "shared.py" not in norm_paths else bad("shared.py leaked (two-dot bug)", str(raw_paths))
    # main() applies normalization: RANGE_SOURCE_REF still resolves to HEAD
    ok("range source ref = HEAD") if norm.split("..")[-1] == "HEAD" else bad("source ref", norm)

print(f"\nRESULT: {P} ok / {F} failed")
sys.exit(1 if F else 0)
