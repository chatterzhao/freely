#!/usr/bin/env python3
"""AT-001..AT-004 — raw-20261210T123321Z: feedback honors capability roles.

`freely feedback` used to read only FREELY_REPO_PLATFORMS from config.toml and
never exported FREELY_PRIMARY_PLATFORM / FREELY_INTAKE_PLATFORMS to the
platform-adapter subprocess.  The adapter therefore fell back to legacy and
created a raw issue on EVERY configured platform, forking primary/intake roles.

The harness copies the real docs/system/workspace tree into an isolated temp
dir, stubs only the platform boundary (platform-adapter.py) and uses the REAL
runtime `cmd_feedback` + REAL source_config + REAL bin/toml2env with a REAL
config.toml.  The stub records the env it received and the create-issue argv.

Run against two source roots:
  RED   : --source-dir <develop-baseline>
  GREEN : --source-dir <this worktree>
Usage: python3 test-feedback-platform-roles.py [--source-dir DIR] [at-001|at-002|at-003|at-004|all]
Exit 0 iff zero failures.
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


STUB_ADAPTER = r'''import json, os, sys
log = os.environ.get("STUB_ENV_LOG", "")
if log:
    with open(log, "a", encoding="utf-8") as f:
        f.write(json.dumps({
            "FREELY_PRIMARY_PLATFORM": os.environ.get("FREELY_PRIMARY_PLATFORM", ""),
            "FREELY_INTAKE_PLATFORMS": os.environ.get("FREELY_INTAKE_PLATFORMS", ""),
            "FREELY_REPO_PLATFORMS": os.environ.get("FREELY_REPO_PLATFORMS", ""),
            "argv": sys.argv[1:],
        }, ensure_ascii=False) + "\n")
print(json.dumps({"gitee": {"status": "created", "issue_id": "GG9"},
                  "github": {"status": "created", "issue_id": "909"}}))
'''

ROLES_CONFIG = (
    'FREELY_REPO_PLATFORMS = "github,gitee"\n'
    'FREELY_PRIMARY_PLATFORM = "gitee"\n'
    'FREELY_INTAKE_PLATFORMS = "github"\n'
)
LEGACY_CONFIG = 'FREELY_REPO_PLATFORMS = "github,gitee"\n'


def build_fixture(config: str) -> Path:
    fix = Path(tempfile.mkdtemp(prefix="freely-fb-roles."))
    (fix / "bin").mkdir(parents=True)
    shutil.copytree(SRC / "docs" / "system" / "workspace", fix / "docs" / "system" / "workspace")
    sy = fix / "docs" / "system" / "workspace" / "scripts" / "sync"
    (sy / "platform-adapter.py").write_text(STUB_ADAPTER, encoding="utf-8")
    toml2env = SRC / "bin" / "toml2env"
    if toml2env.is_file():
        (fix / "bin" / "toml2env").write_text(toml2env.read_text(encoding="utf-8"), encoding="utf-8")
        (fix / "bin" / "toml2env").chmod(0o755)
    (fix / ".freely").mkdir(parents=True, exist_ok=True)
    (fix / ".freely" / "config.toml").write_text(config, encoding="utf-8")
    return fix


def run_feedback(fix: Path) -> tuple[int, str, list[dict]]:
    log = fix / "stub-env.jsonl"
    log.write_text("", encoding="utf-8")
    env = dict(os.environ)
    env.update({
        "STUB_ENV_LOG": str(log),
        "GH_REPO": "o/r",
        "GITEE_REPO": "o/r",
    })
    body_text = (
        "## 根因\\ncreate 路径缺 source_config，角色 env 未传给 adapter。\\n"
        "## 影响\\n新 issue 双平台创建，raw replica 对账失败。\\n"
        "## 修复方案\\n调用 adapter 前 source_config，primary 取 FREELY_PRIMARY_PLATFORM。\\n"
    )
    script = (
        "set -uo pipefail; "
        f'ROOT_DIR="{fix}"; source "$ROOT_DIR/docs/system/workspace/scripts/runtime/freely"; '
        "set +e; cmd_feedback create --title \"fix: probe roles\" --body "
        + f'"{body_text}" '
        "--kind fix; echo \"RC=$?\""
    )
    r = subprocess.run([wbs.bash(), "-c", script], env=env, capture_output=True,
                       text=True, timeout=180)
    calls = []
    if log.is_file():
        for line in log.read_text(encoding="utf-8").splitlines():
            if line.strip():
                try:
                    calls.append(json.loads(line))
                except Exception:
                    pass
    return r.returncode, (r.stdout + "\n" + r.stderr), calls


def static_checks() -> None:
    print("=== STATIC: source_config wiring ===")
    freely = (SRC / "docs/system/workspace/scripts/runtime/freely").read_text(encoding="utf-8")
    start = freely.find("cmd_feedback()")
    end = freely.find("\ncmd_", start + 10)
    whole = freely[start:end if end > start else start + 12000]
    # Narrow to the CREATE branch: the EDIT branch has its own (earlier)
    # platform-adapter call and a different source_config story.
    create_marker = "feedback create (existing behaviour)"
    create_at = whole.find(create_marker)
    body = whole[create_at:] if create_at != -1 else whole
    adapter_at = body.find("platform-adapter.py")
    source_at = body.find("source_config")
    if source_at != -1 and adapter_at != -1 and source_at < adapter_at:
        ok("cmd_feedback source_config() appears before platform-adapter call")
    else:
        bad(f"cmd_feedback source_config before adapter: source_at={source_at} adapter_at={adapter_at}")
    if "FREELY_PRIMARY_PLATFORM" in body:
        ok("cmd_feedback references FREELY_PRIMARY_PLATFORM")
    else:
        bad("cmd_feedback missing FREELY_PRIMARY_PLATFORM")


def behavior_checks(mode: str = "all") -> None:
    print("=== BEHAVIOR: feedback threads capability roles to adapter ===")
    want_roles = mode in ("all", "at-001", "at-002", "at-003")
    want_legacy = mode in ("all", "at-004")
    if want_roles:
        fix = build_fixture(ROLES_CONFIG)
        try:
            rc, out, calls = run_feedback(fix)
            if not calls:
                bad(f"adapter stub got no call. out={out[-800:]}")
            else:
                env_seen = calls[0]
                if mode in ("all", "at-001"):
                    if env_seen.get("FREELY_PRIMARY_PLATFORM") == "gitee":
                        ok("AT-001 feedback adapter env FREELY_PRIMARY_PLATFORM=gitee")
                    else:
                        bad(f"AT-001 feedback adapter env primary={env_seen.get('FREELY_PRIMARY_PLATFORM')!r}")
                if mode in ("all", "at-002"):
                    if env_seen.get("FREELY_INTAKE_PLATFORMS") == "github":
                        ok("AT-002 feedback adapter env FREELY_INTAKE_PLATFORMS=github")
                    else:
                        bad(f"AT-002 feedback adapter env intake={env_seen.get('FREELY_INTAKE_PLATFORMS')!r}")
                if mode in ("all", "at-003"):
                    argv = env_seen.get("argv", [])
                    body_arg = argv[3] if len(argv) > 3 else ""
                    if ("primary_platform: gitee" in body_arg
                            or '"primary_platform": "gitee"' in body_arg):
                        ok("AT-003 raw metadata primary_platform=gitee (role, not configured-first)")
                    else:
                        bad(f"AT-003 primary_platform missing/wrong in body: {body_arg[:260]!r}")
        finally:
            shutil.rmtree(fix, ignore_errors=True)
    if want_legacy:
        lfix = build_fixture(LEGACY_CONFIG)
        try:
            lrc, lout, lcalls = run_feedback(lfix)
            if lcalls and lcalls[0].get("FREELY_PRIMARY_PLATFORM", "") == "":
                ok("AT-004 legacy: adapter env primary empty when role unconfigured")
            else:
                bad(f"AT-004 legacy: primary={lcalls[0].get('FREELY_PRIMARY_PLATFORM') if lcalls else 'no call'!r}")
        finally:
            shutil.rmtree(lfix, ignore_errors=True)


def main() -> int:
    global SRC
    args = sys.argv[1:]
    mode = "all"
    for i, a in enumerate(args):
        if a == "--source-dir" and i + 1 < len(args):
            SRC = Path(args[i + 1]).resolve()
            args = args[:i] + args[i + 2:]
            break
    for a in args:
        if a.startswith("at-") or a in ("static", "behavior", "all"):
            mode = a
    print(f"AT source-dir: {SRC} mode: {mode}")
    if mode in ("static", "all"):
        static_checks()
    if mode in ("behavior", "all") or mode.startswith("at-"):
        behavior_checks(mode)
    print(f"SUMMARY: {PASS} ok, {FAIL} failed")
    return 0 if FAIL == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
