#!/usr/bin/env python3
"""Tests for replica discovery + unregistered replica diagnostics (raw-20261209T083444Z).

Covers:
  AT-001  title marker + match predicate (raw-* and non-raw ids)
  AT-002  unregistered_replica diagnostics: ok replica absent from platform_ids
  AT-003  registered / non-ok replicas produce no false diagnostic
  AT-004  write-side discovery searches all states + paginates (static contract)
  AT-005  gate wires unregistered_replica_diagnostics and fails closed
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT / "docs/system/workspace/scripts/lifecycle"))

import replica_registry as rr  # noqa: E402

failures: list[str] = []


def check(name: str, ok: bool, detail: str = "") -> None:
    if ok:
        print(f"PASS: {name}")
    else:
        print(f"FAIL: {name}{(' — ' + detail) if detail else ''}")
        failures.append(name)


def main() -> int:
    # ── AT-001 marker + match ────────────────────────────────────────────
    check("raw marker is [RAW-<key>]",
          rr.replica_title_marker("raw-20261209T023737Z") == "[RAW-20261209T023737Z]")
    check("non-raw marker is [<id>]",
          rr.replica_title_marker("I-20261209T083444Z-A") == "[I-20261209T083444Z-A]")
    check("match finds raw replica by marker",
          rr.match_raw_replica_title("[RAW-20261209T023737Z] fix: x", "raw-20261209T023737Z"))
    check("match rejects unrelated title",
          not rr.match_raw_replica_title("feat: unrelated", "raw-20261209T023737Z"))

    # ── AT-002 unregistered replica surfaces ─────────────────────────────
    replicas = {
        "gitee": {"status": "ok", "issue_id": "IL1I5N", "title": "old"},
        "github": {"status": "ok", "issue_id": "5175", "title": "new"},
    }
    diags = rr.unregistered_replica_diagnostics(
        ["gitee", "github"], replicas, {"github": {"issue_id": "5175"}})
    check("unregistered gitee replica reported", len(diags) == 1, str(diags))
    if diags:
        d = diags[0]
        check("diagnostic scope/code correct",
              d["scope"] == "gitee" and d["code"] == "unregistered_replica")
        check("diagnostic carries observed issue id", d.get("observed_issue_id") == "IL1I5N")

    # ── AT-003 no false positives ────────────────────────────────────────
    diags_none = rr.unregistered_replica_diagnostics(
        ["gitee", "github"], replicas, {"github": {"issue_id": "5175"}, "gitee": {"issue_id": "IL1I5N"}})
    check("both registered -> no diagnostic", diags_none == [], str(diags_none))
    unknown_replica = {"gitee": {"status": "missing"}, "github": {"status": "ok", "issue_id": "1"}}
    diags_unknown = rr.unregistered_replica_diagnostics(
        ["gitee", "github"], unknown_replica, {"github": {"issue_id": "1"}})
    check("missing replica is not 'unregistered'", diags_unknown == [], str(diags_unknown))

    # ── AT-004 write-side searches all states + paginates ────────────────
    lib = (ROOT / "bin/issue-sync.d/lib-platform.sh").read_text(encoding="utf-8")
    fn_start = lib.find("_gitee_find_by_local_id()")
    fn = lib[fn_start:lib.find("\n}\n", fn_start) + 3] if fn_start >= 0 else ""
    check("gitee discovery uses --state all", "--state all" in fn, fn[:200])
    check("gitee discovery paginates", "--page" in fn and "max_pages" in fn)
    check("gitee discovery no longer open-only",
          "--state open" not in fn, "still uses --state open")

    # ── AT-005 gate wired + fail closed ──────────────────────────────────
    gate = (ROOT / "docs/system/workspace/scripts/lifecycle/raw-reconciliation-gate.py").read_text(encoding="utf-8")
    check("gate imports unregistered helper",
          "unregistered_replica_diagnostics" in gate)
    check("gate fails closed on unregistered replica",
          'receipt["ok"] = False' in gate and '"unregistered_replica"' not in gate.split("unregistered_replica_diagnostics")[0][-200:])

    if failures:
        print(f"\n{len(failures)} check(s) failed")
        return 1
    print("\nAll replica discovery checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
