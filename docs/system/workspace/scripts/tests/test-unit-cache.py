#!/usr/bin/env python3
"""AT-002 — raw-20261202T125040Z.

The unit corpus cache is content-keyed, auditable and invalidatable. Two
consumers must get byte-identical verified output while the corpus executes
ONCE; editing any corpus file or the environment must miss the cache; and
FREELY_UNIT_NO_CACHE=1 must bypass it. No assertion is removed — only the
duplicate execution is eliminated.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import windows_test_support as wbs  # noqa: E402

OK = 0
BAD = 0


def expect(cond: bool, label: str) -> None:
    global OK, BAD
    if cond:
        OK += 1
        print(f"  [ok] {label}")
    else:
        BAD += 1
        print(f"  [FAIL] {label}")


def make_fixture(root: Path) -> tuple[Path, Path]:
    """A tiny unit dir + a run.sh that records how many times it executes."""
    unit = root / "unit"
    unit.mkdir(parents=True)
    shutil.copy(HERE / "unit" / "run_cached.sh", unit / "run_cached.sh")
    (unit / "harness.sh").write_text("# fixture\n", encoding="utf-8")
    (unit / "t-a.sh").write_text("# fixture a\n", encoding="utf-8")
    (unit / "t-b.sh").write_text("# fixture b\n", encoding="utf-8")
    counter = root / "runs.log"
    (unit / "run.sh").write_text(
        "#!/usr/bin/env bash\n"
        f'echo x >> "{counter.as_posix()}"\n'
        'printf "=== t-a.sh\\nSUMMARY: 2 ok, 0 failed\\n"\n'
        'printf "=== t-b.sh\\nSUMMARY: 2 ok, 0 failed\\n"\n'
        'printf "=== unit: 2 file(s), 4 ok, 0 failed\\n"\n'
        "exit 0\n",
        encoding="utf-8",
    )
    os.chmod(unit / "run.sh", 0o755)
    return unit, counter


def invoke(unit: Path, cache: Path, env_extra: dict | None = None) -> subprocess.CompletedProcess:
    env = dict(os.environ)
    env.update({
        "FREELY_UNIT_DIR": str(unit),
        "FREELY_ROOT_DIR": str(unit.parent),
        "FREELY_UNIT_CACHE_DIR": str(cache),
        "TMPDIR": "/tmp",
    })
    if env_extra:
        env.update(env_extra)
    return subprocess.run(
        [wbs.bash(), wbs.posix_path(str(unit / "run_cached.sh"))],
        capture_output=True, text=True, errors="replace", env=env, timeout=60,
    )


def main() -> int:
    with tempfile.TemporaryDirectory(prefix="freely-unit-cache-") as td:
        root = Path(td)
        unit, counter = make_fixture(root)
        cache = root / "cache"

        first = invoke(unit, cache)
        expect(first.returncode == 0 and "4 ok, 0 failed" in first.stdout,
               "first consumer gets the real corpus result")
        expect(counter.exists() and len(counter.read_text().splitlines()) == 1,
               "corpus executed exactly once")

        second = invoke(unit, cache)
        expect(second.returncode == 0 and second.stdout == first.stdout,
               "second consumer gets byte-identical verified output")
        expect(len(counter.read_text().splitlines()) == 1,
               "second consumer did not re-execute the corpus")
        cache_dirs = sorted(p for p in cache.iterdir() if p.is_dir())
        expect(len(cache_dirs) == 1 and (cache_dirs[0] / "out.log").is_file()
               and (cache_dirs[0] / "rc").is_file(),
               "cache is auditable (verified stdout + rc persisted)")

        # Content change must produce a different key -> real execution.
        (unit / "t-a.sh").write_text("# fixture a CHANGED\n", encoding="utf-8")
        changed = invoke(unit, cache)
        expect(changed.returncode == 0 and len(counter.read_text().splitlines()) == 2,
               "editing a corpus file invalidates the cache")
        expect(len([p for p in cache.iterdir() if p.is_dir()]) == 2,
               "content change creates a distinct cache key")

        # Env change must produce a different key.
        env_run = invoke(unit, cache, {"PYTHONUTF8": "0"})
        expect(env_run.returncode == 0 and len(counter.read_text().splitlines()) == 3,
               "environment fingerprint change invalidates the cache")

        # Dependency change (runtime source) must miss the cache too.
        runtime = root / "docs/system/workspace/scripts/runtime"
        runtime.mkdir(parents=True, exist_ok=True)
        (runtime / "freely").write_text("# runtime fixture\n", encoding="utf-8")
        dep_run = invoke(unit, cache, {"PYTHONUTF8": "0"})
        expect(dep_run.returncode == 0 and len(counter.read_text().splitlines()) == 4,
               "runtime dependency change invalidates the cache")

        # Explicit bypass must not read the cache.
        before = len(counter.read_text().splitlines())
        bypass = invoke(unit, cache, {"FREELY_UNIT_NO_CACHE": "1"})
        expect(bypass.returncode == 0 and len(counter.read_text().splitlines()) == before + 1,
               "FREELY_UNIT_NO_CACHE=1 bypasses the cache")

    print(f"SUMMARY: {OK} ok, {BAD} failed")
    return 0 if BAD == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
