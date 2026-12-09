#!/usr/bin/env python3
"""Tests: scan excludes doing-labeled issues and supports --label.

raw-20261209T104345Z: list_open_issue_records discarded labels and scan had
no label dimension, so an issue already claimed (doing) on another device was
still picked up as a candidate. The adapter must carry normalized labels and
the scan must filter candidates by label.
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
SCAN = ROOT / "docs/system/workspace/scripts/runtime/task-lifecycle-scan.py"
PA = ROOT / "docs/system/workspace/scripts/sync/platform-adapter.py"

failures: list[str] = []


def check(name: str, ok: bool, detail: str = "") -> None:
    if ok:
        print(f"PASS: {name}")
    else:
        print(f"FAIL: {name}{(' — ' + detail) if detail else ''}")
        failures.append(name)


def load(path: Path, name: str):
    parent = path.parent
    for p in (str(parent), str(parent.parent / "sync"), str(parent.parent / "lifecycle")):
        if p not in sys.path:
            sys.path.insert(0, p)
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod


def main() -> int:
    scan = load(SCAN, "task_lifecycle_scan")
    pa = load(PA, "platform_adapter")

    # ── AT-004: label normalization ─────────────────────────────────────
    names = pa.issue_label_names([{"name": "Doing"}, "KIND/RAW", {"name": ""}])
    check("label names normalized", names == ["doing", "kind/raw"], str(names))

    # ── AT-004: both platform record shapes carry labels ────────────────
    gitee = pa.open_issue_record("gitee", {
        "number": "IL1TEST", "title": "[RAW-X] t", "state": "open", "labels": ["doing"],
    })
    github = pa.open_issue_record("github", {
        "number": 42, "title": "[RAW-Y] t", "state": "OPEN",
        "labels": [{"name": "kind/raw"}],
    })
    check("gitee record carries labels", gitee.get("labels") == ["doing"], str(gitee))
    check("github record carries labels", github.get("labels") == ["kind/raw"], str(github))

    filt = scan.filter_open_issues_by_label
    issues = {
        "1": {"title": "[RAW-A] a", "labels": [{"name": "doing"}]},
        "2": {"title": "[RAW-B] b", "labels": ["kind/raw"]},
        "3": {"title": "[RAW-C] c"},
    }

    # ── AT-001: default excludes doing ──────────────────────────────────
    out = filt(issues)
    check("default excludes doing", set(out) == {"2", "3"}, str(out))

    # ── AT-002: explicit doing label includes doing ─────────────────────
    out = filt(issues, "doing")
    check("explicit doing label includes doing", set(out) == {"1"}, str(out))

    # ── AT-003: explicit non-doing label does not implicitly exclude ────
    mixed = {
        "1": {"labels": ["doing", "kind/raw"]},
        "2": {"labels": ["kind/raw"]},
    }
    out = filt(mixed, "kind/raw")
    check("explicit non-doing label does not implicitly exclude doing",
          set(out) == {"1", "2"}, str(out))

    if failures:
        print(f"\n{len(failures)} check(s) failed")
        return 1
    print("\nAll scan label-filter checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
