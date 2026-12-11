#!/usr/bin/env python3
"""AT-001..AT-003 — raw-20261211T080419Z: feedback treats role 'skipped' as success.

Harness: isolated temp copy of docs/system/workspace, real cmd_feedback +
source_config + toml2env, stub platform-adapter returning primary=created and
intake=skipped (the capability-role contract). Asserts exit code and stderr.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import windows_test_support as wbs

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent.parent.parent.parent
SRC = Path(os.environ.get("ACP_SOURCE_ROOT", str(REPO))).resolve()

PASS = 0
FAIL = 0


def ok(m: str) -> None:
    global PASS
    PASS += 1
    print(f"  [ok] {m}")


def bad(m: str) -> None:
    global FAIL
    FAIL += 1
    print(f"  [FAIL] {m}")


STUB = r'''import json, os, sys
if os.environ.get("STUB_ERROR_MODE"):
    print(json.dumps({"gitee": {"status": "error", "error": "boom"}}))
else:
    print(json.dumps({"gitee": {"status": "created", "issue_id": "GG1"},
                      "github": {"status": "skipped", "reason": "intake issue entry only"}}))
'''
CONFIG = ('FREELY_REPO_PLATFORMS = "github,gitee"\n'
          'FREELY_PRIMARY_PLATFORM = "gitee"\n'
          'FREELY_INTAKE_PLATFORMS = "github"\n')


def run_feedback(src: Path, error_mode: bool = False) -> tuple[int, str]:
    fix = Path(tempfile.mkdtemp(prefix="freely-fb-skip."))
    try:
        (fix / "bin").mkdir(parents=True)
        shutil.copytree(src / "docs" / "system" / "workspace", fix / "docs" / "system" / "workspace")
        sy = fix / "docs" / "system" / "workspace" / "scripts" / "sync"
        (sy / "platform-adapter.py").write_text(STUB, encoding="utf-8")
        toml2env = src / "bin" / "toml2env"
        if toml2env.is_file():
            (fix / "bin" / "toml2env").write_text(toml2env.read_text(encoding="utf-8"), encoding="utf-8")
            (fix / "bin" / "toml2env").chmod(0o755)
        (fix / ".freely").mkdir(exist_ok=True)
        (fix / ".freely" / "config.toml").write_text(CONFIG, encoding="utf-8")
        env = dict(os.environ)
        env.update({"GH_REPO": "o/r", "GITEE_REPO": "o/r"})
        if error_mode:
            env["STUB_ERROR_MODE"] = "1"
        body = ("## 根因\\nskipped 被误判失败。\\n"
                "## 影响\\nfeedback 假失败。\\n"
                "## 修复方案\\n识别 skipped 为成功。\\n")
        script = ("set -uo pipefail; "
                  f'ROOT_DIR="{fix}"; source "$ROOT_DIR/docs/system/workspace/scripts/runtime/freely"; '
                  "set +e; cmd_feedback create --title \"fix: probe skipped\" --body "
                  + f'"{body}" ' "--kind fix; echo \"RC=$?\"")
        r = subprocess.run([wbs.bash(), "-c", script], env=env, capture_output=True,
                           text=True, timeout=180)
        return r.returncode, r.stdout + "\n" + r.stderr
    finally:
        shutil.rmtree(fix, ignore_errors=True)


def main() -> int:
    global SRC
    args = sys.argv[1:]
    for i, a in enumerate(args):
        if a == "--source-dir" and i + 1 < len(args):
            SRC = Path(args[i + 1]).resolve()
            args = args[:i] + args[i + 2:]
            break
    mode = args[0] if args else "all"
    print(f"source-dir: {SRC} mode: {mode}")

    if mode in ("all", "at-001", "at-002"):
        rc, out = run_feedback(SRC)
        if mode in ("all", "at-001"):
            if rc == 0:
                ok("AT-001 feedback rc=0 when intake skipped")
            else:
                bad(f"AT-001 feedback rc={rc} (expected 0): {out[-500:]}")
        if mode in ("all", "at-002"):
            if "ERROR" not in out and "skipped" in out:
                ok("AT-002 skipped logged without ERROR")
            else:
                bad(f"AT-002 stderr/out mismatch: {out[-500:]}")
    if mode in ("all", "at-003"):
        rc, out = run_feedback(SRC, error_mode=True)
        if rc == 1:
            ok("AT-003 real platform error still fails (rc=1)")
        else:
            bad(f"AT-003 error mode rc={rc} (expected 1): {out[-400:]}")
    print(f"SUMMARY: {PASS} ok, {FAIL} failed")
    return 0 if FAIL == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
