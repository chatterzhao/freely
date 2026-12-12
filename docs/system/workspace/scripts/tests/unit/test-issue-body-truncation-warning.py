#!/usr/bin/env python3
"""Unit test — raw-20261210T102534Z: issue_create_contract must warn when the
platform body is truncated instead of silently dropping lines."""
from __future__ import annotations

import importlib.util
import io
import tempfile
from contextlib import redirect_stderr
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
MODULE = ROOT / "docs/system/workspace/scripts/sync/issue_create_contract.py"

PASS = 0
FAIL = 0


def check(name: str, cond: bool, detail: str = "") -> None:
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f"[ok] {name}")
    else:
        FAIL += 1
        print(f"[FAIL] {name}" + (f" — {detail}" if detail else ""))


def main() -> int:
    spec = importlib.util.spec_from_file_location("icc", MODULE)
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)

    header = "---\nschema_version: '1'\nkind: fix\n---\n\n"
    body = header + "\n".join(f"line-{i}" for i in range(97)) + "\n"
    with tempfile.TemporaryDirectory() as td:
        f = Path(td) / "issue.md"
        f.write_text(body, encoding="utf-8")
        meta, md = mod.strip_frontmatter(body)
        err = io.StringIO()
        with redirect_stderr(err):
            out = mod.platform_body("raw-TEST", "t", meta, md, 80)
        warning = err.getvalue()
        check("body truncated to max lines", len(out.splitlines()) <= 82)
        check("warns on truncation", "截断" in warning or "truncat" in warning.lower(),
              repr(warning[:200]))
        check("warning names dropped line count", "17" in warning or "80" in warning,
              repr(warning[:200]))

    print(f"SUMMARY: {PASS} ok, {FAIL} failed")
    return 0 if FAIL == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
