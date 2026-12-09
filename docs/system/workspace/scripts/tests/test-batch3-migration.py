#!/usr/bin/env python3
"""Regression: batch3 implementation-in-bin migration (raw-20261128T123615Z)."""
from __future__ import annotations
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[5]
moves = {
    "freely-review": "docs/system/workspace/scripts/worktree/freely-review",
    "git-worktree-guard": "docs/system/workspace/scripts/worktree/git-worktree-guard",
    "issue-index": "docs/system/workspace/scripts/lifecycle/issue-index",
    "test-pre-merge-selfhost": "docs/system/workspace/scripts/tests/test-pre-merge-selfhost",
}
ok = True
for name, rel in moves.items():
    impl = ROOT / rel
    wrapper = ROOT / "bin" / name
    if not impl.is_file():
        print(f"  [FAIL] missing implementation {rel}")
        ok = False
        continue
    text = wrapper.read_text(encoding="utf-8")
    if rel not in text or "exec bash" not in text:
        print(f"  [FAIL] bin/{name} not a delegate wrapper")
        ok = False
    else:
        print(f"  [ok] {name} migrated")
print(f"SUMMARY: {1 if ok else 0} ok, {0 if ok else 1} failed")
sys.exit(0 if ok else 1)
