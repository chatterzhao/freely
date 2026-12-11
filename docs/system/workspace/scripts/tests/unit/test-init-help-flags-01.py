#!/usr/bin/env python3
"""Unit checks for init --help flags and targeted missing-arg error (raw-20261210T083230Z)."""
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
    start = s.index("cmd_init()")
    h1 = s.index("INIT_HELP", start)
    help_block = s[h1 + len("INIT_HELP"):s.index("INIT_HELP", h1 + 1)]
    flags = ["--tool-adapter-policy", "--reasoning-effort", "--reset", "--accept-default-autonomy", "--force", "--reason"]
    missing = [f for f in flags if f not in help_block]
    return (not missing, "init help lists all flags" if not missing else f"missing flags: {missing}")


def c2():
    s = read()
    start = s.index("cmd_init()")
    seg = s[start:start + 3000]
    ok = "usage" not in seg.split('[[ -n "$intent"', 1)[-1].split("done", 1)[0]
    return (ok, "missing-arg path does not call global usage" if ok else "missing-arg still calls global usage")


def c3():
    s = read()
    ok = "缺少必填参数" in s
    return (ok, "targeted missing-arg error present" if ok else "targeted error missing")


check("AT-001-help-flags", c1)
check("AT-002-no-global-usage-on-missing-arg", c2)
check("AT-002-targeted-error", c3)
ok_count = sum(1 for ok, _, _ in results if ok)
print(f"SUMMARY: {ok_count} ok, {len(results) - ok_count} failed")
sys.exit(0 if ok_count == len(results) else 1)
