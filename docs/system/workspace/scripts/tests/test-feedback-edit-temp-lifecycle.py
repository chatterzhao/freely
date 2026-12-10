#!/usr/bin/env python3
"""AT-001/AT-002 for raw-20261210T100818Z / #5291.

feedback edit discovery path must not lie about local issue.md write-back,
must clean up its /tmp stub on success and failure, and must preserve the
real-local-document path. Runs against the real runtime source.
"""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile
from pathlib import Path

OK: list[str] = []
FAIL: list[str] = []


def check(name: str, cond: bool, detail: str = "") -> None:
    (OK if cond else FAIL).append(name)
    print(f"  [{'ok' if cond else 'FAIL'}] {name}" + ("" if cond else f" — {detail}"))


def main() -> int:
    src = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parents[5]
    text = (src / "docs/system/workspace/scripts/runtime/freely").read_text(
        encoding="utf-8", errors="replace")
    start = text.find('if [[ "$_subcmd" == "edit" ]]')
    end = text.find('if [[ "$_subcmd" == "help" ]]', start)
    edit = text[start:end] if start >= 0 and end > start else ""
    check("edit branch extracted from real source", bool(edit))

    lines = edit.splitlines()
    check("stub/真实文档区分标志存在", "_tmp_issue=0" in edit,
          "baseline 无 _tmp_issue 标志")
    check("mktemp 分支设置 stub 标志",
          any("mktemp" in ln and "_tmp_issue=1" in ln for ln in lines),
          "mktemp 后未标记 stub")
    check("本地写回受 stub 标志门控",
          any("_tmp_issue -eq 0" in ln and "has_body" in ln for ln in lines),
          "本地写回未按 _tmp_issue 门控")
    check("stub 路径输出 platform-only 提示",
          "platform-only" in edit,
          "缺少 platform-only 提示，仍谎报本地已更新")
    check("成功路径含临时文件清理",
          any(ln.strip().startswith("if (( _tmp_issue )); then rm -f") for ln in lines),
          "成功路径无 rm")
    check("真实本地文档路径回归保留",
          'echo "[feedback] local issue.md body updated"' in edit,
          "真实路径提示丢失")

    # Functional: execute the cleanup line from the real source against a real temp file.
    cleanup = [ln.strip() for ln in lines if ln.strip().startswith("if (( _tmp_issue )); then rm -f")]
    if cleanup:
        fd, p = tempfile.mkstemp(prefix="freely-feedback-edit-issue.")
        os.close(fd)
        snippet = f"_tmp_issue=1; _issue_file={p!r}; {cleanup[0]}"
        r = subprocess.run(["bash", "-c", snippet], capture_output=True, text=True)
        check("cleanup 行在真实文件上生效", not os.path.exists(p),
              f"rc={r.returncode}, stderr={r.stderr[:120]}")
        if os.path.exists(p):
            os.unlink(p)
    else:
        check("cleanup 行在真实文件上生效", False, "源码中找不到清理行")

    print(f"SUMMARY: {len(OK)} ok, {len(FAIL)} failed")
    return 0 if not FAIL else 1


if __name__ == "__main__":
    raise SystemExit(main())
