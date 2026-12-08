#!/usr/bin/env python3
"""Acceptance test for platform credential guidance (raw-20261208T111125Z).

Each check maps to one AT in the owner pre-tests. The test is deliberately
file-and-contract based so it runs RED on baseline (files/functions absent)
and GREEN once the guided setup and adapter diagnosis land.
"""
from __future__ import annotations

import importlib.util
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
SYNC = ROOT / "docs/system/workspace/scripts/sync"
sys.path.insert(0, str(SYNC))

ok = 0
failed = 0


def check(name: str, cond: bool, detail: str = "") -> None:
    global ok, failed
    if cond:
        ok += 1
        print(f"  [ok] {name}")
    else:
        failed += 1
        print(f"  [FAIL] {name}: {detail}")


def read(rel: str) -> str:
    p = ROOT / rel
    if not p.is_file():
        return ""
    return p.read_text(encoding="utf-8")


# AT-001: example file
example = read("templates/credentials.env.example")
for token, needle in [
    ("github token URL", "https://github.com/settings/personal-access-tokens/new"),
    ("gitee token URL", "https://gitee.com/profile/personal_access_tokens"),
    ("github field", "GITHUB_ACCESS_TOKEN"),
    ("gitee field", "GITEE_ACCESS_TOKEN"),
    ("chmod", "600"),
]:
    check(f"example: {token}", needle in example, "missing in credentials.env.example")

# AT-002: interactive script + dispatch
script = read("docs/system/workspace/scripts/runtime/credentials-setup.sh")
check("script: hidden input", "read -rs" in script or "read -s" in script, "no hidden read")
check("script: chmod 600", "chmod 600" in script, "no chmod 600")
check("script: newline-safe rewrite", "awk" in script and ">>" in script, "no dedupe+append")
check("dispatch: bin/freely", "credentials-setup" in read("bin/freely"), "no dispatch")

# AT-003: adapter diagnosis
adapter = read("docs/system/workspace/scripts/sync/platform-adapter.py")
check("adapter: doctor function", "def credentials_doctor" in adapter, "no credentials_doctor")
check("adapter: gitee detection uses doctor", 'credentials_doctor("gitee")' in adapter, "gitee not wired")
check("adapter: github detection uses doctor", 'credentials_doctor("github")' in adapter, "github not wired")

if "def credentials_doctor" in adapter:
    spec = importlib.util.spec_from_file_location("pa_under_test", SYNC / "platform-adapter.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["pa_under_test"] = mod
    spec.loader.exec_module(mod)

    saved = {k: os.environ.pop(k, None) for k in ("GH_TOKEN", "GITHUB_TOKEN", "GITEE_ACCESS_TOKEN", "GITEE_TOKEN")}
    saved_env_file = os.environ.get("FREELY_ENV_FILE")
    os.environ["FREELY_ENV_FILE"] = str(ROOT / ".freely/no-such-credentials.env")
    try:
        d_gh = mod.credentials_doctor("github")
        d_gt = mod.credentials_doctor("gitee")
        check("doctor: github BLOCKING hint", (not d_gh["ok"]) and "personal-access-tokens" in d_gh["hint"] and "credentials-setup" in d_gh["hint"], str(d_gh))
        check("doctor: gitee BLOCKING hint", (not d_gt["ok"]) and "gitee.com/profile/personal_access_tokens" in d_gt["hint"] and "credentials-setup" in d_gt["hint"], str(d_gt))
        os.environ["GITHUB_ACCESS_TOKEN"] = "test-only-value"
        check("doctor: token-only ok", mod.credentials_doctor("github")["ok"], "token candidate not recognised")
    finally:
        if saved_env_file is None:
            os.environ.pop("FREELY_ENV_FILE", None)
        else:
            os.environ["FREELY_ENV_FILE"] = saved_env_file
        for k, v in saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v

print(f"SUMMARY: {ok} ok, {failed} failed")
sys.exit(1 if failed else 0)
