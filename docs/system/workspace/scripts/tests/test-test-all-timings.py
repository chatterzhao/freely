#!/usr/bin/env python3
"""Regression test for bin/test-all per-case timing (raw-20261201T092635Z).

Drives bin/test-all against a tiny synthetic corpus (two slow, one fast shell case,
one fast py case) twice, then checks:
AT-001: .freely/run/test-all-timings.json exists after each run and its `tests`
        list length equals the selected subset size (4).
AT-002: stdout still contains `[test-all] verified subset` and `SUMMARY:` lines,
        AND now contains a `[test-all] slow tests` section.

The real 500+ corpus is never executed: we copy bin/test-all, patch its
ROOT_DIR / TESTS_DIR / CORPUS lists / timings paths, and run --ci.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path
import windows_test_support as wbs  # raw-20261207T095011Z: no WSL shim


def find_root(start: Path) -> Path:
    for anc in [start] + list(start.parents):
        if (anc / ".git").exists():
            return anc
    return start


ROOT = find_root(Path(__file__).resolve())
TEST_ALL = ROOT / "bin/test-all"


def _make_corpus(d: Path) -> None:
    d.mkdir(parents=True, exist_ok=True)
    (d / "test-slow-a.sh").write_text("#!/usr/bin/env bash\nsleep 1\necho ok\nexit 0\n", encoding="utf-8")
    (d / "test-slow-b.sh").write_text("#!/usr/bin/env bash\nsleep 1\necho ok\nexit 0\n", encoding="utf-8")
    (d / "test-fast.sh").write_text("#!/usr/bin/env bash\necho ok\nexit 0\n", encoding="utf-8")
    (d / "test-fast.py").write_text("print('ok')\n", encoding="utf-8")
    for f in d.glob("*.sh"):
        f.chmod(0o755)


def _patched_runner(corpus: Path, cache: Path) -> Path:
    text = TEST_ALL.read_text(encoding="utf-8", errors="replace")
    # Point the runner at the synthetic corpus and isolated timings cache.
    text = text.replace(
        'ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)"',
        f'ROOT_DIR="{ROOT}"', 1)
    text = text.replace(
        'TESTS_DIR="$ROOT_DIR/docs/system/workspace/scripts/tests"',
        f'TESTS_DIR="{corpus}"', 1)
    # Replace the three corpus arrays with our 4 synthetic cases.
    corpus_block = (
        "CORE=(\n  test-slow-a.sh\n  test-slow-b.sh\n  test-fast.sh\n  test-fast.py\n)\n"
        "CI_CORE=(\n  test-slow-a.sh\n  test-slow-b.sh\n  test-fast.sh\n  test-fast.py\n)\n"
        "EXTRA=()\n"
    )
    text, n = re.subn(r"CORE=\(.*?\)\n\nCI_CORE=\(.*?\)\n\nEXTRA=\(.*?\)",
                      corpus_block,
                      text, count=1, flags=re.S)
    if n == 0:
        text, n2 = re.subn(r"CORE=\(.*?\)\nCI_CORE=\(.*?\)\nEXTRA=\(.*?\)",
                           corpus_block, text, count=1, flags=re.S)
        if n2 == 0:
            raise RuntimeError("could not locate corpus arrays in bin/test-all")
    # Patch the timings paths with our tokens (added by this feature; no-op pre-fix).
    text = text.replace(
        'TIMINGS_JSON="$ROOT_DIR/.freely/run/test-all-timings.json"',
        f'TIMINGS_JSON="{cache}/test-all-timings.json"')
    text = text.replace(
        'TIMINGS_PREV="$ROOT_DIR/.freely/run/test-all-timings.prev.json"',
        f'TIMINGS_PREV="{cache}/test-all-timings.prev.json"')
    text = text.replace(
        'TIMINGS_TSV="$ROOT_DIR/.freely/run/test-all-timings.tsv"',
        f'TIMINGS_TSV="{cache}/test-all-timings.tsv"')
    p = corpus / "_test_all_patched.sh"
    p.write_text(text, encoding="utf-8")
    p.chmod(0o755)
    return p


def _env() -> dict:
    env = dict(os.environ)
    if os.path.isdir("/workspace/.bin"):
        env["PATH"] = "/workspace/.bin" + os.pathsep + env.get("PATH", "")
    return env


def _run_once(corpus: Path, cache: Path) -> subprocess.CompletedProcess:
    runner = _patched_runner(corpus, cache)
    return subprocess.run(wbs.bash_args(runner,  "--ci"), capture_output=True,
                          text=True, errors="replace", timeout=300, env=_env())


def at001() -> int:
    with tempfile.TemporaryDirectory(prefix="at-test-all-timings-") as td:
        t = Path(td)
        corpus = t / "corpus"
        _make_corpus(corpus)
        cache = t / "cache"
        cache.mkdir()
        ok = True
        for _ in range(2):
            r = _run_once(corpus, cache)
            if r.returncode != 0:
                ok = False
        tj = cache / "test-all-timings.json"
        if not tj.is_file():
            print("FAIL at-001: timings file missing")
            return 1
        data = json.loads(tj.read_text(encoding="utf-8"))
        tests = data.get("tests", [])
        if ok and len(tests) == 4:
            print(f"PASS at-001: timings file written with all cases ({len(tests)})")
            return 0
        print(f"FAIL at-001: timings file missing / wrong (tests={len(tests)}, ok={ok})")
        return 1


def at002() -> int:
    with tempfile.TemporaryDirectory(prefix="at-test-all-timings2-") as td:
        t = Path(td)
        corpus = t / "corpus"
        _make_corpus(corpus)
        cache = t / "cache"
        cache.mkdir()
        r = _run_once(corpus, cache)
        out = (r.stdout or "") + (r.stderr or "")
        has_subset = "[test-all] verified subset" in out
        has_summary = "SUMMARY:" in out
        has_slow = "[test-all] slow tests" in out
        if has_subset and has_summary and has_slow:
            print("PASS at-002: SUMMARY contract intact and slow tests printed")
            return 0
        print(f"FAIL at-002: contract/slow-tests missing (subset={has_subset} summary={has_summary} slow={has_slow})")
        return 1


CASES = {"at-001": at001, "at-002": at002}


def main() -> int:
    if len(sys.argv) > 1:
        fn = CASES.get(sys.argv[1])
        if fn is None:
            print(f"unknown case: {sys.argv[1]}", file=sys.stderr)
            return 2
        return fn()
    rc = 0
    for n in ("at-001", "at-002"):
        rc |= CASES[n]()
    return 0 if rc == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())