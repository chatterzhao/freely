#!/usr/bin/env python3
"""Unit check: init no longer advertises or self-calls the nonexistent --ai flag."""
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../../../.."))
FREELY = os.path.join(ROOT, "docs/system/workspace/scripts/runtime/freely")
s = open(FREELY, encoding="utf-8").read()
results = []


def check(name, ok, detail):
    results.append((ok, name, detail))
    print(f"[{'ok' if ok else 'FAIL'}] {name}: {detail}")


start = s.index("cmd_init()")
init_seg = s[start:start + 30000]
bad = [line for line in init_seg.splitlines() if "--ai" in line and "start-lead-agent" not in line]
check("AT-001-no-ai-in-init", not bad, "no --ai in init hints/self-call" if not bad else f"still present: {bad[:2]}")

hint = "freely init --project $candidate --intent <abs_file> --constitution <abs_file> --tool-adapter <name>"
check("AT-002-hint-updated", hint in s, "hint uses --tool-adapter" if hint in s else "hint still uses --ai")

n = sum(1 for ok, _, _ in results if ok)
print(f"SUMMARY: {n} ok, {len(results) - n} failed")
sys.exit(0 if n == len(results) else 1)
