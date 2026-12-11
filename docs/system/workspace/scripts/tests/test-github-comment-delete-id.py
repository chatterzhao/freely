#!/usr/bin/env python3
"""AT-001/AT-002 — raw-20261211T080409Z: github comment ids must be numeric.

list_issue_comments used `gh issue view --json comments`, whose `id` is a
GraphQL node id (IC_kw...).  The module-level comment-delete contract requires
a numeric id (REST issues/comments/{id}), so the id could never be deleted.

RED   : --source-dir <baseline>   (node id -> FAIL)
GREEN : --source-dir <worktree>   (REST numeric id -> PASS)
"""
from __future__ import annotations

import importlib.util
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent.parent.parent.parent
SRC = Path(os.environ.get("ACP_SOURCE_ROOT", str(REPO))).resolve()

PASS = 0
FAIL = 0


def check(name: str, cond: bool, detail: str = "") -> None:
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f"  [ok] {name}")
    else:
        FAIL += 1
        print(f"  [FAIL] {name}" + (f" — {detail}" if detail else ""))


def main() -> int:
    global SRC
    args = sys.argv[1:]
    for i, a in enumerate(args):
        if a == "--source-dir" and i + 1 < len(args):
            SRC = Path(args[i + 1]).resolve()
            args = args[:i] + args[i + 2:]
            break
    print(f"source-dir: {SRC}")

    adapter_path = SRC / "docs/system/workspace/scripts/sync/platform-adapter.py"
    spec = importlib.util.spec_from_file_location("pa_080409", str(adapter_path))
    mod = importlib.util.module_from_spec(spec)
    sys.modules["pa_080409"] = mod
    spec.loader.exec_module(mod)

    calls: list[list[str]] = []

    class FakeResult:
        returncode = 0
        stdout = ""
        stderr = ""

    def fake_run_text(cmd, **kwargs):
        calls.append(list(cmd))
        r = FakeResult()
        if "issue" in cmd and "view" in cmd:
            # GraphQL-shaped response (old implementation)
            import json as _json
            r.stdout = _json.dumps({"comments": [{"id": "IC_kwDO_example",
                                                   "author": {"login": "x"},
                                                   "body": "stray"}]})
        elif "api" in cmd and any("issues/5299/comments" in str(c) for c in cmd):
            # REST-shaped response (fixed implementation)
            import json as _json
            r.stdout = _json.dumps([{"id": 12345, "user": {"login": "x"},
                                     "body": "stray", "created_at": "2026-01-01T00:00:00Z"}])
        return r

    mod.run_text = fake_run_text
    os.environ["FREELY_PLATFORM_REPO"] = "o/r"
    h = mod.GitHubHandler()
    comments = h.list_issue_comments("5299")

    # AT-001: id is numeric (usable by comment-delete)
    ids = [str(c.get("id", "")) for c in comments]
    check("AT-001 comment ids are numeric", bool(ids) and all(i.isdigit() for i in ids), f"ids={ids}")
    # AT-002: REST list endpoint used
    used_rest = any("api" in c and any("issues/5299/comments" in str(x) for x in c) for c in calls)
    check("AT-002 REST comments endpoint used", used_rest, f"calls={calls}")
    print(f"SUMMARY: {PASS} ok, {FAIL} failed")
    return 0 if FAIL == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
