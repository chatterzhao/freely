#!/usr/bin/env python3
"""Unit check: init aborts when DB daemon is not reachable (raw-20261210T082846Z)."""
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../../../.."))
FREELY = os.path.join(ROOT, "docs/system/workspace/scripts/runtime/freely")
n = 0


def check(name, ok, detail):
    global n
    print(f"[{'ok' if ok else 'FAIL'}] {name}: {detail}")
    if ok:
        n += 1


s = open(FREELY, encoding="utf-8").read()
start = s.index("cmd_init()")
seg = s[start:start + 30000]
check("AT-001-db-gate", 'db.ping >/dev/null 2>&1 || { log_error "freely DB daemon failed to start; init aborted"; return 1; }' in seg,
      "DB daemon readiness gate present" if 'init aborted' in seg else "no failure branch after polling")
check("AT-002-no-unconditional-complete", seg.index("init aborted") < seg.index("init complete") if 'init aborted' in seg else False,
      "gate precedes init complete")
print(f"SUMMARY: {n} ok, {2 - n} failed")
sys.exit(0 if n == 2 else 1)
