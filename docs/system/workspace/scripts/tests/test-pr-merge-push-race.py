#!/usr/bin/env python3
"""Verify pr-merge-guarded reconciles remote develop before pushing (raw-20261211T014924Z).

Same script proves RED on an unwired tree and GREEN on the fixed tree.
"""
import argparse
import pathlib
import sys


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True)
    args = ap.parse_args()
    src = (pathlib.Path(args.project) / "docs/system/workspace/scripts/worktree/pr-merge-guarded").read_text(
        encoding="utf-8", errors="replace")

    checks = [
        ("S1 reconcile helper exists", "reconcile_develop_before_push() {" in src),
        ("S2 behind is checked against remote", 'HEAD..$remote/develop' in src),
        ("S3 non-interactive merge before push", 'git merge --no-edit "$remote/develop"' in src),
    ]
    ok = failed = 0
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
