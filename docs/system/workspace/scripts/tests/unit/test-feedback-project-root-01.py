#!/usr/bin/env python3
"""Unit checks: feedback reads platform config from project root, not SELF_ROOT (raw-20261210T082608Z)."""
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../../../.."))
FREELY = os.path.join(ROOT, "docs/system/workspace/scripts/runtime/freely")
results = []


def check(name, fn):
    try:
        ok, detail = fn()
    except Exception as exc:
        ok, detail = False, f"exception: {exc}"
    results.append((ok, name, detail))
    print(f"[{'ok' if ok else 'FAIL'}] {name}: {detail}")


def read():
    with open(FREELY, encoding="utf-8") as fh:
        return fh.read()


def c1():
    s = read()
    start = s.index("cmd_feedback()")
    seg = s[start:start + 25000]
    ok = 'source_config "$(resolve_project_or_fail "" 1)"' in seg
    return (ok, "source_config uses project root" if ok else "source_config still uses SELF_ROOT")


def c2():
    s = read()
    start = s.index("cmd_feedback()")
    seg = s[start:start + 25000]
    bad = 'freely_config.py" print --project "$SELF_ROOT"' in seg
    return (not bad, "config lookup does not use SELF_ROOT" if not bad else "config lookup still uses SELF_ROOT")


def c3():
    s = read()
    ok = 'freely_config.py" print --project "$(resolve_project_or_fail "" 1)"' in s
    return (ok, "config lookup uses project root" if ok else "project-root lookup missing")


check("AT-001-source-config-project-root", c1)
check("AT-001-no-selfroot-config", c2)
check("AT-002-project-root-lookup", c3)
n = sum(1 for ok, _, _ in results if ok)
print(f"SUMMARY: {n} ok, {len(results) - n} failed")
sys.exit(0 if n == len(results) else 1)
