#!/usr/bin/env python3
"""Unit test: feedback edit distinguishes a discovery stub from a real issue.md.

Covers raw-20261210T100818Z — the edit branch must not write back or claim a
local write for a /tmp stub, and must remove the stub on success.
"""
import os
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
EDIT_SOURCE = ROOT / "docs" / "system" / "workspace" / "scripts" / "runtime" / "freely"


def _edit_branch() -> tuple[str, list[str]]:
    text = EDIT_SOURCE.read_text(encoding="utf-8", errors="replace")
    start = text.find('if [[ "$_subcmd" == "edit" ]]')
    end = text.find('if [[ "$_subcmd" == "help" ]]', start)
    assert start >= 0 and end > start, "edit branch not found in runtime source"
    return text[start:end], text[start:end].splitlines()


def test_stub_flag_is_declared_and_set_on_mktemp():
    _, lines = _edit_branch()
    assert any("_tmp_issue=0" in ln for ln in lines)
    assert any("mktemp" in ln and "_tmp_issue=1" in ln for ln in lines)


def test_local_write_back_is_gated_by_stub_flag():
    _, lines = _edit_branch()
    assert any("_tmp_issue -eq 0" in ln and "has_body" in ln for ln in lines)


def test_platform_only_message_exists():
    edit, _ = _edit_branch()
    assert "platform-only" in edit


def test_cleanup_line_deletes_real_temp_file():
    _, lines = _edit_branch()
    cleanup = [ln.strip() for ln in lines
               if ln.strip().startswith("if (( _tmp_issue )); then rm -f")]
    assert cleanup, "no cleanup line found in edit branch"
    fd, path = tempfile.mkstemp(prefix="freely-feedback-edit-issue.")
    os.close(fd)
    try:
        snippet = f"_tmp_issue=1; _issue_file={path!r}; {cleanup[0]}"
        result = subprocess.run(["bash", "-c", snippet], capture_output=True, text=True)
        assert result.returncode == 0, result.stderr
        assert not os.path.exists(path), "cleanup line did not remove the temp file"
    finally:
        if os.path.exists(path):
            os.unlink(path)


if __name__ == "__main__":
    test_stub_flag_is_declared_and_set_on_mktemp()
    test_local_write_back_is_gated_by_stub_flag()
    test_platform_only_message_exists()
    test_cleanup_line_deletes_real_temp_file()
    print("all feedback-edit stub-lifecycle unit assertions passed")
