#!/usr/bin/env python3
"""Unit checks for ensure-acp-binary registry path / stderr / triplet (raw-20261210T082727Z)."""
import os
import re
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../../../.."))
RUNTIME = os.path.join(ROOT, "docs/system/workspace/scripts/runtime")
ENSURE = os.path.join(RUNTIME, "ensure-acp-binary")
PATHS = os.path.join(RUNTIME, "paths.sh")
FREELY = os.path.join(RUNTIME, "freely")
REGISTRY = os.path.join(ROOT, "docs/system/workspace/tools/tool-registry.toml")

results = []


def check(name, fn):
    try:
        ok, detail = fn()
    except Exception as exc:  # noqa: BLE001
        ok, detail = False, f"exception: {exc}"
    results.append((ok, name, detail))
    print(f"[{'ok' if ok else 'FAIL'}] {name}: {detail}")


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def c1():
    s = read(ENSURE)
    bad = 'REGISTRY="$SCRIPT_DIR/tool-registry.toml"' in s
    return (not bad, "no hardcoded SCRIPT_DIR registry" if not bad else "hardcoded $SCRIPT_DIR/tool-registry.toml still present")


def c2():
    ok = "freely_tool_registry_path" in read(ENSURE)
    return (ok, "uses freely_tool_registry_path" if ok else "missing freely_tool_registry_path")


def c3():
    ok = "freely_tool_registry_query_path" in read(ENSURE)
    return (ok, "uses freely_tool_registry_query_path" if ok else "missing freely_tool_registry_query_path")


def c4():
    s = read(FREELY)
    m = re.search(r'"\$ensure_script" --tool[^\n]*2>/dev/null', s)
    bad = bool(m and "2>/dev/null" in m.group(0))
    return (not bad, "caller does not swallow stderr" if not bad else "caller still uses 2>/dev/null for ensure_script")


def c5():
    s = read(ENSURE)
    ok = bool(re.search(r'MINGW[^)]*\)', s)) and "windows-gnu" in s
    return (ok, "MINGW triplet present" if ok else "no MINGW/windows-gnu triplet branch")


def c6():
    ok = os.path.isfile(REGISTRY) and "freely_tool_registry_path" in read(PATHS)
    return (ok, "accessor source and registry exist" if ok else "accessor or registry missing")


check("AT-001-no-hardcoded-registry", c1)
check("AT-001-registry-accessor", c2)
check("AT-001-query-accessor", c3)
check("AT-002-stderr-not-swallowed", c4)
check("AT-002-mingw-triplet", c5)
def c7():
    proc = subprocess.run(
        ["bash", ENSURE, "--tool", "claude", "--dry-run"],
        text=True, capture_output=True,
    )
    ok = proc.returncode == 0 and "claude-agent-acp" in proc.stdout
    return (ok, f"dry-run prints binary (rc={proc.returncode}, err={proc.stderr.strip()[:120]})" if ok else f"dry-run failed: rc={proc.returncode} out={proc.stdout.strip()[:80]} err={proc.stderr.strip()[:120]}")


check("sanity-accessor-and-registry", c6)
check("AT-001-dry-run-end-to-end", c7)

ok_count = sum(1 for ok, _, _ in results if ok)
print(f"SUMMARY: {ok_count} ok, {len(results) - ok_count} failed")
sys.exit(0 if ok_count == len(results) else 1)
