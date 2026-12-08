#!/usr/bin/env python3
"""Regression test: unit cache fingerprint must include the real python3
interpreter and PATH, so a failure produced under one environment is not
replayed under a different (correct) environment.

AT-001 (unit): run_cached.sh's `_fingerprint` references sys.executable and PATH.
AT-002 (behavioural): running run_cached.sh under two different python3 dirs for
the same corpus yields two distinct cache keys (a miss on interpreter change).
"""
from __future__ import annotations

import os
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
RUN_CACHED = ROOT / "docs/system/workspace/scripts/tests/unit/run_cached.sh"


def at001() -> int:
    text = RUN_CACHED.read_text(encoding="utf-8", errors="replace")
    if "sys.executable" in text and "PATH" in text:
        print("PASS at-001: fingerprint includes interpreter and PATH")
        return 0
    print("FAIL at-001: fingerprint lacks interpreter/PATH")
    return 1


def _make_unit(dirpath: Path) -> None:
    dirpath.mkdir(parents=True, exist_ok=True)
    (dirpath / "run.sh").write_text(
        "#!/usr/bin/env bash\necho '1 file(s), 1 ok, 0 failed'\nexit 0\n", encoding="utf-8")
    (dirpath / "harness.sh").write_text("", encoding="utf-8")
    (dirpath / "t-probe.sh").write_text("", encoding="utf-8")


def at002() -> int:
    with tempfile.TemporaryDirectory(prefix="at-unit-cache-") as td:
        t = Path(td)
        unit = t / "unit"
        _make_unit(unit)
        cache = t / "cache"
        pyA = t / "pyA"
        pyB = t / "pyB"
        pyA.mkdir(); pyB.mkdir()
        real = os.path.realpath(sys.executable)
        (pyA / "python3").symlink_to(real)
        alt = "/usr/bin/python3"
        # Prefer a genuinely different interpreter; fall back to a distinct path.
        if os.path.exists(alt):
            (pyB / "python3").symlink_to(alt)
        else:
            (pyB / "python3").symlink_to(real)

        base_path = os.environ.get("PATH", "")
        env = dict(os.environ)
        env["FREELY_UNIT_DIR"] = str(unit)
        env["FREELY_UNIT_CACHE_DIR"] = str(cache)
        env["FREELY_ROOT_DIR"] = str(ROOT)

        ok = True
        for pybin in (pyA, pyB):
            env["PATH"] = str(pybin) + os.pathsep + base_path
            r = subprocess.run(wbs.bash_args(RUN_CACHED), capture_output=True, text=True,
                               errors="replace", timeout=300, env=env)
            if r.returncode != 0:
                ok = False
        keys = [p.name for p in cache.iterdir()] if cache.is_dir() else []
        keys = [k for k in keys if (cache / k).is_dir()]
        if ok and len(set(keys)) >= 2:
            print("PASS at-002: interpreter change misses cache (2 keys)")
            return 0
        print(f"FAIL at-002: same cache key reused across interpreters (keys={sorted(set(keys))})")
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
