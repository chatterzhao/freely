#!/usr/bin/env python3
"""Regression test for raw-20261207T055200Z: a GitHub `gh issue list` transport
failure (non-zero rc, TLS/GraphQL timeout) must NOT be reported as a raw replica
missing (`status=missing`). It must surface as `unknown`/`degraded` so the gate
can retry instead of hard-blocking pr-create.

AT-001 (behavioural): GitHubHandler.search_raw_issue() returns None when the
        underlying `gh issue list` exits non-zero (so `_discover_one` reports
        unknown, not missing).
AT-002 (guarantee): a genuine zero-match (rc==0, empty list) still resolves to
        `{"matches": []}` -> missing (safety guard: true absence is not retried
        forever).

Usage: python3 test-gh-search-transport-not-missing.py [at-001|at-002] [--source-dir DIR]
"""
from __future__ import annotations

import argparse
import importlib.util
import os
import sys
import types
from pathlib import Path

OK = 0
FAIL = 0


def check(name: str, cond: bool, detail: str = "") -> None:
    global OK, FAIL
    if cond:
        OK += 1
        print(f"ok   {name}")
    else:
        FAIL += 1
        print(f"FAIL {name}" + (f" — {detail}" if detail else ""))


def find_root(start: Path) -> Path:
    for anc in [start] + list(start.parents):
        if (anc / ".git").exists():
            return anc
    return start


ROOT = find_root(Path(__file__).resolve())
SYNC = ROOT / "docs/system/workspace/scripts/sync"
RUNTIME = ROOT / "docs/system/workspace/scripts/runtime"
for p in (str(SYNC), str(RUNTIME)):
    if p not in sys.path:
        sys.path.insert(0, p)
os.environ.setdefault("FREELY_PROJECT_ROOT", str(ROOT))


def load_adapter():
    spec = importlib.util.spec_from_file_location("platform_adapter_4944", SYNC / "platform-adapter.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def make_handler(mod, run_text_impl):
    h = mod.GitHubHandler()
    h._repo = lambda: "chatterzhao/freely"
    mod.run_text = run_text_impl
    return h


def at001() -> int:
    mod = load_adapter()
    # gh issue list exits non-zero (TLS timeout).
    def failing(_args, **kwargs):
        return types.SimpleNamespace(returncode=7, stdout="", stderr="TLS handshake timeout")
    h = make_handler(mod, failing)
    r = h.search_raw_issue("20261204T130216Z")
    check("transport failure returns None (not empty matches)", r is None, repr(r))
    return 0 if FAIL == 0 else 1


def at002() -> int:
    mod = load_adapter()
    # gh issue list exits 0 with empty list -> genuine no match.
    def empty(_args, **kwargs):
        return types.SimpleNamespace(returncode=0, stdout="[]", stderr="")
    h = make_handler(mod, empty)
    r = h.search_raw_issue("20261204T130216Z")
    check("genuine zero-match returns empty matches", isinstance(r, dict) and r.get("matches") == [], repr(r))
    return 0 if FAIL == 0 else 1


CASES = {"at-001": at001, "at-002": at002}


def main() -> int:
    global OK, FAIL
    ap = argparse.ArgumentParser()
    ap.add_argument("case", nargs="?", default="")
    ap.add_argument("--source-dir", default="")
    args = ap.parse_args()
    # source-dir only affects doc evidence; module path stays in this tree.
    if args.case:
        fn = CASES.get(args.case)
        if fn is None:
            print(f"unknown case: {args.case}", file=sys.stderr)
            return 2
        return fn()
    rc = 0
    for n in ("at-001", "at-002"):
        FAIL = 0
        rc |= CASES[n]()
    print(f"SUMMARY: {OK} ok, {FAIL} failed")
    return 0 if rc == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())