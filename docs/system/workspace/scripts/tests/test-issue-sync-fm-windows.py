#!/usr/bin/env python3
"""Regression: issue-sync frontmatter helpers are Windows-safe (raw-20261201T061214Z)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
text = (ROOT / "bin/issue-sync.d/lib-frontmatter.sh").read_text(encoding="utf-8")
get_fn = text.split("_fm_get() {", 1)[1].split("}", 1)[0] if "_fm_get() {" in text else ""
has_fn = text.split("_fm_has_key() {", 1)[1].split("}", 1)[0] if "_fm_has_key() {" in text else ""
set_fn = text.split("_fm_set() {", 1)[1].split("}", 1)[0] if "_fm_set() {" in text else ""

checks = [
    ("stdin read in _fm_get", "sys.stdin.buffer.read()" in get_fn),
    ("stdin read in _fm_has_key", "sys.stdin.buffer.read()" in has_fn),
    ("native path in _fm_set", "_py_path" in set_fn),
    ("no silent swallow", all("2>/dev/null || true" not in fn for fn in (get_fn, set_fn, has_fn))),
]
ok = all(cond for _, cond in checks)
for name, cond in checks:
    print(f"  [{'ok' if cond else 'FAIL'}] {name}")
print(f"SUMMARY: {sum(1 for _, c in checks if c)} ok, {sum(1 for _, c in checks if not c)} failed")
sys.exit(0 if ok else 1)
