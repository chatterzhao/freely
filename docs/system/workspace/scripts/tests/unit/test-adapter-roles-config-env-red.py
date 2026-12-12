#!/usr/bin/env python3
"""Unit test — raw-20261211T080723Z.

Adapter role consumers must read roles from config.toml (env overrides), not
from os.environ alone. Without this, a gitee-primary/github-intake repo falls
back to legacy all-platform behaviour and intake blocks the lifecycle.
"""
from __future__ import annotations

import importlib.util
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
ADAPTER = ROOT / "docs/system/workspace/scripts/sync/platform-adapter.py"

PASS = 0
FAIL = 0


def check(name: str, cond: bool, detail: str = "") -> None:
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f"[ok] {name}")
    else:
        FAIL += 1
        print(f"[FAIL] {name}" + (f" — {detail}" if detail else ""))


def load_adapter(project: Path):
    for key in ("FREELY_PRIMARY_PLATFORM", "FREELY_INTAKE_PLATFORMS",
                "FREELY_CI_PLATFORM", "FREELY_CI_REQUIRED"):
        os.environ.pop(key, None)
    os.environ["FREELY_PROJECT_ROOT"] = str(project)
    spec = importlib.util.spec_from_file_location("pa_under_test", ADAPTER)
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod


def main() -> int:
    with tempfile.TemporaryDirectory() as td:
        project = Path(td)
        (project / ".freely").mkdir()
        (project / ".freely" / "config.toml").write_text(
            'FREELY_REPO_PLATFORMS = "gitee,github"\n'
            'FREELY_PRIMARY_PLATFORM = "gitee"\n'
            'FREELY_INTAKE_PLATFORMS = "github"\n',
            encoding="utf-8",
        )
        pa = load_adapter(project)

        required, optional = pa._issue_write_targets(
            {"github": {"issue_id": "123"}}
        )
        check("issue write targets = primary only",
              required == ["gitee"] and optional == ("github",),
              f"required={required} optional={optional}")

        claims = pa._claim_platforms()
        check("doing claim set = primary only", claims == ["gitee"],
              f"claims={claims}")

        seen: list[str] = []
        def lister(platform: str):
            seen.append(platform)
            return []
        pa.pr_open_check("test-branch", platforms=["github", "gitee"], lister=lister)
        check("PR open check probes primary first",
              seen and seen[0] == "gitee", f"seen={seen}")

    print(f"SUMMARY: {PASS} ok, {FAIL} failed")
    return 0 if FAIL == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
