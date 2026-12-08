#!/usr/bin/env python3
"""Regression: issue-sync Gitee update must preserve the `doing` claim label.

raw-20261208T080623Z (#5018): ``issue_create_contract.labels_for`` never
includes ``doing``, and ``bin/issue-sync.d/lib-platform.sh:_gitee_update``
writes that label set whole-sale via ``gitee-issue.py update --labels ...``;
Gitee PATCH replaces the entire label list, silently dropping an active claim.

This test pins the pure ``preserve_doing`` helper and the ``cmd_update`` wiring:
preserve merges an existing ``doing`` (case-insensitive, no duplicates) and is a
no-op when ``doing`` is absent (so ``remove_label``'s explicit list is untouched).

Usage: python3 ...test-gitee-update-preserve-doing.py [--source-dir DIR]
"""
from __future__ import annotations

import argparse
import importlib.util
import sys
from pathlib import Path
from types import SimpleNamespace

OK = 0
FAIL = 0


def check(name: str, cond: bool, detail: str = "") -> None:
    global OK, FAIL
    if cond:
        OK += 1
        print(f"ok   {name}")
    else:
        FAIL += 1
        print(f"FAIL {name}" + (f" — {detail}" if detail else ""))


def load_module(root: Path):
    path = root / "docs/system/workspace/scripts/runtime/gitee-issue.py"
    sys.path.insert(0, str(path.parent))
    spec = importlib.util.spec_from_file_location("gitee_issue_pd", path)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)
    return module


def main() -> int:
    global OK, FAIL
    ap = argparse.ArgumentParser()
    ap.add_argument("--source-dir", default="")
    args = ap.parse_args()
    root = Path(args.source_dir).resolve() if args.source_dir else Path(__file__).resolve().parents[5]
    mod = load_module(root)

    check("preserve_doing implemented", hasattr(mod, "preserve_doing"))

    if hasattr(mod, "preserve_doing"):
        out = mod.preserve_doing("kind/raw,phase/proposed", ["doing", "kind/raw"])
        check("AT-001 preserve merges doing", "doing" in [x.strip() for x in out.split(",")], out)
        # case-insensitive
        out2 = mod.preserve_doing("kind/raw", ["DOING"])
        check("AT-001 preserve is case-insensitive", "doing" in [x.strip().lower() for x in out2.split(",")], out2)
        # no duplicate
        out3 = mod.preserve_doing("doing,kind/raw", ["doing"])
        check("AT-002 no duplicate", out3.split(",").count("doing") == 1, out3)
        # absent doing -> noop (remove_label explicit list untouched)
        out4 = mod.preserve_doing("kind/raw,phase/proposed", ["kind/raw", "phase/proposed"])
        check("AT-002 absent doing -> noop", "doing" not in [x.strip().lower() for x in out4.split(",")], out4)

    # cmd_update wiring: with --preserve-doing, cmd_update reads current labels
    # and applies preserve_doing before PATCH.
    captured = {}

    def fake_get(**kwargs):
        return {"labels": [{"name": "doing"}, {"name": "kind/raw"}]}

    def fake_api_request(**kwargs):
        captured.update(kwargs)
        if kwargs.get("method") == "GET":
            return fake_get(**kwargs)
        return {"status": "updated"}

    mod.api_request = fake_api_request
    ns = SimpleNamespace(repo="zhaoquan/freely", number="123", title="", body="",
                         state=None, assignee=None, collaborators=None,
                         labels="kind/raw,phase/proposed", priority=None,
                         body_file=None, preserve_doing=True)
    mod.cmd_update(ns)
    sent_labels = captured.get("body", {}).get("labels")
    check("AT-003 cmd_update preserves doing on PATCH", sent_labels and "doing" in sent_labels, str(sent_labels))
    # without the flag, no GET read and labels passed through unchanged
    captured.clear()
    ns2 = SimpleNamespace(repo="zhaoquan/freely", number="123", title="", body="",
                          state=None, assignee=None, collaborators=None,
                          labels="kind/raw", priority=None, body_file=None,
                          preserve_doing=False)
    mod.cmd_update(ns2)
    check("AT-003 no preserve flag -> labels unchanged", captured.get("body", {}).get("labels") == "kind/raw",
          str(captured.get("body", {}).get("labels")))

    print(f"\n{OK} ok, {FAIL} failed")
    return 1 if FAIL else 0


if __name__ == "__main__":
    raise SystemExit(main())