#!/usr/bin/env python3
"""raw-20261210T135832Z: --json mode must emit no dev banner.

Uses REAL subprocess streams (no merged stdout/stderr) so the assertion is
about the wrapper's actual output isolation, not the harness that merges.
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
FREELY = ROOT / "bin" / "freely"
BANNER = "freely [dev]"

results = []


def check(name, fn):
    try:
        fn()
        print(f"[ok] {name}")
        results.append((name, True))
    except AssertionError as exc:
        print(f"[FAIL] {name}: {exc}")
        results.append((name, False))


def run(*args):
    return subprocess.run(
        [str(FREELY), *args], capture_output=True, text=True, cwd=str(ROOT)
    )


def test_json_stdout_parses():
    p = run("harness-status", "--project", str(ROOT), "--json")
    assert p.returncode == 0, f"exit={p.returncode}, err={p.stderr[:200]}"
    data = json.loads(p.stdout)
    assert "project" in data, f"unexpected json keys: {list(data)[:5]}"


def test_json_stderr_no_banner():
    p = run("harness-status", "--project", str(ROOT), "--json")
    assert BANNER not in p.stderr, f"banner leaked to stderr: {p.stderr[:200]!r}"
    assert BANNER not in p.stdout, f"banner leaked to stdout: {p.stdout[:80]!r}"


def test_non_json_keeps_banner():
    p = run("no-such-command-json-banner-probe")
    assert BANNER in p.stderr, f"dev banner lost on non-json command: {p.stderr[:200]!r}"


if __name__ == "__main__":
    check("json stdout parses as JSON", test_json_stdout_parses)
    check("json mode has no dev banner", test_json_stderr_no_banner)
    check("non-json still prints banner", test_non_json_keeps_banner)
    ok = sum(1 for _, passed in results if passed)
    failed = len(results) - ok
    print(f"SUMMARY: {ok} ok, {failed} failed")
    sys.exit(1 if failed else 0)
