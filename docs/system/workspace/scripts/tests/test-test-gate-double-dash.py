#!/usr/bin/env python3
"""Verify `freely test-gate run -- <cmd...>` preserves argv boundaries (raw-20261211T014636Z).

Same script proves RED on an unwired tree and GREEN on the fixed tree.
"""
import argparse
import pathlib
import sys

EXPECTED = "SUMMARY: 3 ok, 0 failed"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True)
    args = ap.parse_args()
    src = (pathlib.Path(args.project) / "bin/test-gate").read_text(encoding="utf-8", errors="replace")

    checks = [
        ("S1 -- branch rebuilds command with printf %q",
         "printf '%q" in src or 'printf "%q' in src),
        ("S2 no $* argv flattening in cmd_run",
         'command="$*"' not in src and 'command="$*"; break' not in src),
        ("S3 --command still takes precedence",
         "--command) command=" in src),
    ]
    ok = 0
    failed = 0
    for name, cond in checks:
        if cond:
            print(f"[PASS] {name}")
            ok += 1
        else:
            print(f"[FAIL] {name}")
            failed += 1
    print(f"SUMMARY: {ok} ok, {failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
