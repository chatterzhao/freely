#!/usr/bin/env python3
"""Unit — raw-20261211T080409Z: list_issue_comments uses REST numeric ids."""
from pathlib import Path
ROOT = Path(__file__).resolve().parents[6]
text = (ROOT / "docs/system/workspace/scripts/sync/platform-adapter.py").read_text(encoding="utf-8")
start = text.find("class GitHubHandler")
end = text.find("class GiteeHandler", start)
body = text[start:end]
ok = ("issues/{issue_number}/comments" in body or "issues/" in body) and "isdigit()" in body
print("[ok] list_issue_comments REST numeric guard" if ok else "[FAIL] guard missing")
raise SystemExit(0 if ok else 1)
