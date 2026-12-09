#!/usr/bin/env python3
"""Pre-tests for raw-20261209T075227Z: docs-migrate.py CLI entry."""
import argparse
import os
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "..", ".."))
DOCS = os.path.join(ROOT, "bin", "docs")
FREELY = os.path.join(ROOT, "bin", "freely")
LEGACY_UNIT = os.path.join(ROOT, "docs", "system", "workspace", "scripts", "tests", "unit", "test-docs-migrate.py")
results = []


def run(cmd):
    return subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=60)


def check(at, name, fn):
    try:
        fn()
        results.append((at, name, True, ""))
    except Exception as e:  # noqa: BLE001
        results.append((at, name, False, f"{type(e).__name__}: {e}"))


def at001():
    assert os.path.isfile(DOCS), "bin/docs missing"
    assert os.access(DOCS, os.X_OK), "bin/docs not executable"
    r = run(["bash", DOCS, "--help"])
    assert r.returncode == 0, f"bin/docs --help rc={r.returncode}: {r.stderr[:200]}"
    assert "migrate" in r.stdout and "scan" in r.stdout, "bin/docs help lacks subcommands"


def at002():
    r = run(["bash", FREELY, "docs", "migrate", "--help"])
    assert r.returncode == 0, f"freely docs migrate --help rc={r.returncode}: {r.stderr[:200]}"
    assert "--field" in r.stdout, "migrate help lacks --field"
    r2 = run(["bash", FREELY, "docs", "scan", "--help"])
    assert r2.returncode == 0, f"freely docs scan --help rc={r2.returncode}: {r2.stderr[:200]}"
    assert "--limit" in r2.stdout, "scan help lacks --limit"


def at003():
    assert os.path.isfile(LEGACY_UNIT), "legacy unit test missing"
    r = run([sys.executable, LEGACY_UNIT])
    assert r.returncode == 0, f"legacy unit failed: {r.stdout[-300:]}"


AT = {"at001": [at001], "at002": [at002], "at003": [at003]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only")
    args = ap.parse_args()
    for key in ([args.only] if args.only else list(AT)):
        for fn in AT[key]:
            check(key.upper(), fn.__name__, fn)
    ok = sum(1 for r in results if r[2])
    for at, name, passed, err in results:
        print(f"[{'PASS' if passed else 'FAIL'}] {at} {name} — {err}")
    print(f"SUMMARY: {ok} ok, {len(results) - ok} failed")
    return 0 if ok == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
