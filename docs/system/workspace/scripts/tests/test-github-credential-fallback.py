#!/usr/bin/env python3
"""AT-001 — raw-20261202T130058Z.

Proves the GitHub write channel discovers credentials and downgrades channels:
a weak env token that 403s on GraphQL and REST must not abort the write; the
next candidate (configured GITHUB_ACCESS_TOKEN) is tried and its REST success
wins. Receipts name the real source/channel and never leak a token value.
"""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "sync"))
sys.path.insert(0, str(HERE.parent / "runtime"))

import github_credential as gc  # noqa: E402

OK = 0
BAD = 0


def expect(cond: bool, label: str) -> None:
    global OK, BAD
    if cond:
        OK += 1
        print(f"  [ok] {label}")
    else:
        BAD += 1
        print(f"  [FAIL] {label}")


def fake(returncode: int, out: str = "", err: str = "") -> subprocess.CompletedProcess:
    return subprocess.CompletedProcess(args=[], returncode=returncode, stdout=out, stderr=err)


def main() -> int:
    weak = "ghp_WEAK_TOKEN_VALUE"
    strong = "github_pat_STRONG_TOKEN_VALUE"
    calls: list[tuple[str, dict]] = []

    def fake_run_text(cmd, **kwargs):
        env = kwargs.get("env", {})
        token = env.get("GH_TOKEN", "")
        calls.append((cmd[1] if len(cmd) > 1 and cmd[0] == "gh" else cmd[0], env))
        if token == weak:
            return fake(1, err="GraphQL: Resource not accessible by personal access token")
        if token == strong:
            if cmd[1:3] == ["api", "--method"]:
                return fake(0, out='{"number": "4812", "html_url": "https://github.com/o/r/issues/4812"}')
            return fake(1, err="GraphQL: Resource not accessible by personal access token")
        return fake(1, err="bad credentials")

    original_run_text = gc.run_text
    original_value = gc.freely_env_value
    original_token = os.environ.get("GH_TOKEN")
    try:
        os.environ["GH_TOKEN"] = weak
        gc.run_text = fake_run_text
        gc.freely_env_value = lambda *keys: strong if "GITHUB_ACCESS_TOKEN" in keys else None

        out = gc.write(
            ["issue", "create", "--repo", "o/r", "--title", "t", "--body", "b"],
            "POST", "repos/o/r/issues", {"title": "t", "body": "b"},
        )

        expect(out.ok, "write succeeds despite weak first candidate")
        expect(out.source == "credentials.env:GITHUB_ACCESS_TOKEN",
               "receipt names the configured strong credential")
        expect(out.strategy == "rest", "receipt names REST as the winning channel")
        expect(len(out.diagnostics) == 3, "diagnostics cover every failed candidate/channel (winning REST omitted)")
        expect(all(d["class"] == "permission" for d in out.diagnostics),
               "all failures classified as permission, not missing")
        joined = str(out.receipt)
        expect(weak not in joined and strong not in joined, "receipt never leaks a token value")
        expect(any(c[0] == "api" for c in calls), "REST gh api was actually invoked")
    finally:
        gc.run_text = original_run_text
        gc.freely_env_value = original_value
        if original_token is None:
            os.environ.pop("GH_TOKEN", None)
        else:
            os.environ["GH_TOKEN"] = original_token

    print(f"SUMMARY: {OK} ok, {BAD} failed")
    return 0 if BAD == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
