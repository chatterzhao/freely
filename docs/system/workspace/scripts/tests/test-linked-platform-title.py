#!/usr/bin/env python3
"""AT-001 — raw-20261210T050107Z: linked I-* platform title must be `[I-*]: <title>`.

Bug: scaffold_linked emits H1 `# {id}: {title}` with no `issue_title` frontmatter;
_issue_title() falls back to that H1; platform_title() returns `[{id}] {title}`
=> `[I-*] I-*: title` (double ID, no colon). User requires `[I-*]: <title>`.

This test calls the shared contracts directly (pure, no platform I/O):
  1. platform_title(linked, plain title) -> "[id]: plain title"
  2. platform_title(linked, "{id}: plain title") -> "[id]: plain title" (strip inner ID, legacy)
  3. scaffold_linked(...) frontmatter declares issue_title: plain title
  4. platform_title(raw, ...) contract unchanged

Run (RED on unfixed code, GREEN after fix): python3 test-linked-platform-title.py
Exit 0 iff zero failures; prints SUMMARY.
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent
sys.path.insert(0, str(SCRIPTS / "sync"))
sys.path.insert(0, str(SCRIPTS / "lifecycle"))

from raw_title_contract import platform_title  # noqa: E402

FAILURES: list[str] = []
TOTAL: list[int] = [0]

LID = "I-20260101T000000Z-A"
TITLE = "plain title"


def check(cond: bool, msg: str) -> None:
    TOTAL[0] += 1
    if cond:
        print("  ok   " + msg)
    else:
        print("  FAIL " + msg)
        FAILURES.append(msg)


def test_platform_title_linked_colon() -> None:
    got = platform_title(LID, "linked", TITLE)
    check(got == f"[{LID}]: {TITLE}",
          f"linked title uses colon and no inner ID (got {got!r})")


def test_platform_title_strips_inner_id() -> None:
    got = platform_title(LID, "linked", f"{LID}: {TITLE}")
    check(got == f"[{LID}]: {TITLE}",
          f"legacy inner ID is stripped (got {got!r})")


def test_platform_title_raw_unchanged() -> None:
    got = platform_title("raw-20260101T000000Z", "raw", TITLE)
    check(got.startswith("[RAW-20260101T000000Z] "),
          f"raw branch contract unchanged (got {got!r})")


def test_scaffold_linked_declares_issue_title() -> None:
    import meta_scaffold
    text = meta_scaffold.scaffold_linked(
        issue_id=LID, title=TITLE, milestone="M-20260101T000000Z-A",
        raw_key="raw-20260101T000000Z",
    )
    check(f"issue_title: {TITLE}" in text,
          "scaffold_linked frontmatter declares issue_title: <plain title>")


def main() -> int:
    for fn in (test_platform_title_linked_colon,
               test_platform_title_strips_inner_id,
               test_platform_title_raw_unchanged,
               test_scaffold_linked_declares_issue_title):
        try:
            fn()
        except Exception as exc:  # noqa: BLE001
            check(False, f"{fn.__name__} raised {type(exc).__name__}: {exc}")
    failed = len(FAILURES)
    ok = TOTAL[0] - failed
    print(f"SUMMARY: {ok} ok, {failed} failed")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
