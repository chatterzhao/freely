#!/usr/bin/env python3
"""RED test: adapter must expose a ci-role consumer that queries check-runs."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
P = ROOT / "docs/system/workspace/scripts/sync/platform-adapter.py"
fails = []


def check(name, ok, detail=""):
    print(("ok   " if ok else "FAIL ") + name + ((" " + detail) if detail else ""))
    if not ok:
        fails.append(name)


s = P.read_text(encoding="utf-8")
check("AT-001 adapter exposes ci consumer",
      any(x in s for x in ("ci_checks_for_roles", "list_ci_checks_for", "resolve_ci_checks")))
check("AT-002 ci consumer calls list_ci_checks",
      s.count("list_ci_checks(") >= 2)
check("AT-003 ci consumer scoped to roles.ci",
      "roles.ci" in s and any(x in s for x in ("ci_checks_for_roles", "list_ci_checks_for", "resolve_ci_checks")))
print(f"SUMMARY: {3 - len(fails)} ok, {len(fails)} failed")
raise SystemExit(1 if fails else 0)
