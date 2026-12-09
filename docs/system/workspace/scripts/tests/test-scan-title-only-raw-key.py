#!/usr/bin/env python3
"""Tests: scan associates platform issues to raw by TITLE only, [I-*] excluded.

raw-20261209T104351Z: ``extract_raw_key(title + body)`` treated an ``[I-*]``
issue (whose body references ``raw-...`` via promoted_from etc.) as a replica
of that raw. The scan must key on the stable title prefix and never scan body.
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
SCAN = ROOT / "docs/system/workspace/scripts/runtime/task-lifecycle-scan.py"

failures: list[str] = []


def check(name: str, ok: bool, detail: str = "") -> None:
    if ok:
        print(f"PASS: {name}")
    else:
        print(f"FAIL: {name}{(' — ' + detail) if detail else ''}")
        failures.append(name)


def load_scan():
    runtime = SCAN.parent
    for p in (str(runtime), str(runtime.parent / "sync"), str(runtime.parent / "lifecycle")):
        if p not in sys.path:
            sys.path.insert(0, p)
    spec = importlib.util.spec_from_file_location("task_lifecycle_scan", SCAN)
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod


def main() -> int:
    mod = load_scan()
    f = mod.platform_issue_raw_key

    # ── AT-001 [RAW-*] title → raw key ──────────────────────────────────
    check("[RAW-*] title yields raw key",
          f("[RAW-20261209T023737Z] fix: something") == "20261209T023737Z")

    # ── AT-002 [I-*] title → None even with raw ref in title text ───────
    check("[I-*] title yields None",
          f("[I-20261209T080930Z-A] I-20261209T080930Z-A: usage compat") is None)
    check("[I-*] title referencing raw- still None",
          f("[I-20261209T080930Z-A] promote from raw-20261209T080930Z") is None)

    # ── AT-003 legacy unprefixed title falls back to title raw-* search ──
    check("legacy title fallback finds raw-*",
          f("fix: raw-20261209T023737Z broke") == "20261209T023737Z")

    # ── AT-004 body is never consulted by the helper ────────────────────
    check("title without any raw ref has no key",
          f("just a normal issue") is None)

    # ── AT-005 _build_raw_key_index excludes [I-*], includes [RAW-*] ─────
    platform_issues = {
        "5196": {"issue_id": "5196", "title": "[RAW-20261209T023737Z] fix: x", "platform": "github"},
        "5200": {"issue_id": "5200", "title": "[I-20261209T080930Z-A] I-...: y", "platform": "github"},
    }
    index = mod._build_raw_key_index(platform_issues)
    check("[RAW-*] indexed", "20261209T023737Z" in index, str(index))
    check("[I-*] not indexed as a raw", "20261209T080930Z" not in index, str(index))

    if failures:
        print(f"\n{len(failures)} check(s) failed")
        return 1
    print("\nAll scan title-only association checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
