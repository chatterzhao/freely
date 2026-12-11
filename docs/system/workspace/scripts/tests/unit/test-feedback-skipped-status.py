#!/usr/bin/env python3
"""Unit — raw-20261211T080419Z: cmd_feedback recognizes status=skipped."""
from pathlib import Path
ROOT = Path(__file__).resolve().parents[6]
text = (ROOT / "docs/system/workspace/scripts/runtime/freely").read_text(encoding="utf-8")
start = text.find("cmd_feedback()")
end = text.find("
cmd_", start + 10)
body = text[start:end if end > start else start + 12000]
m = body.find("feedback create (existing behaviour)")
body = body[m:] if m != -1 else body
ok = '"skipped"' in body and "_err_count=$((_err_count + 1))" in body
print("[ok] cmd_feedback skipped branch present" if ok else "[FAIL] cmd_feedback skipped branch missing")
raise SystemExit(0 if ok else 1)
