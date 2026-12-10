#!/usr/bin/env python3
"""Verify `freely issue-index` is wired as a thin command (raw-20261210T122017Z).

Static checks (S1/S2) pin the dispatch contract; end-to-end checks (E1/E2)
execute the real CLI against a minimal throwaway project so the index build
stays fast. Pass --project to run against any checkout, so the same script
proves RED on an unwired tree and GREEN on the fixed tree.
"""
import argparse
import pathlib
import subprocess
import sys
import tempfile


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True)
    args = ap.parse_args()
    root = pathlib.Path(args.project).resolve()

    ok = 0
    failed = 0

    def check(name: str, cond: bool, detail: str = "") -> None:
        nonlocal ok, failed
        if cond:
            print(f"[PASS] {name}")
            ok += 1
        else:
            print(f"[FAIL] {name} {detail}")
            failed += 1

    freely = (root / "bin/freely").read_text(encoding="utf-8", errors="replace")
    wrapper = (root / "bin/issue-index").read_text(encoding="utf-8", errors="replace")

    check("S1 bin/freely dispatches issue-index to bin/issue-index",
          '"issue-index"' in freely and "bin/issue-index" in freely)
    check("S2 bin/issue-index forwards --project ROOT_DIR",
          "--project" in wrapper and '"$ROOT_DIR"' in wrapper)

    # Minimal throwaway project: exercises the real CLI + --project forwarding
    # without rebuilding the full repo index (thousands of issue.md files).
    with tempfile.TemporaryDirectory(prefix="issue-index-dispatch-") as td:
        mini = pathlib.Path(td)
        (mini / "docs/B1-docs").mkdir(parents=True)
        (mini / "docs/B2-docs").mkdir(parents=True)
        proc = subprocess.run(
            [str(root / "bin/freely"), "issue-index", "--project", str(mini)],
            cwd=str(root), capture_output=True, text=True, timeout=60,
        )
    combined = proc.stdout + proc.stderr
    check("E1 freely issue-index exit code 0",
          proc.returncode == 0, f"rc={proc.returncode} out={combined[:200]!r}")
    check("E2 output has no unknown command",
          "unknown command" not in combined.lower(), f"out={combined[:200]!r}")

    print(f"SUMMARY: {ok} ok, {failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
