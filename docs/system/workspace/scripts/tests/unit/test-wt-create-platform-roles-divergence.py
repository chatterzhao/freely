#!/usr/bin/env python3
"""RED/GREEN regression for raw-20261211T082756Z.

wt-create's develop divergence gate must compare only code remotes (primary),
not every configured remote. An intake platform's develop may lag harmlessly.
"""
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
WTCREATE = ROOT / "docs/system/workspace/scripts/worktree/wt-create"
ROLES = ROOT / "docs/system/workspace/scripts/runtime/platform-roles.sh"


def main():
    src = WTCREATE.read_text(encoding="utf-8")
    assert "freely_platform_code_remotes" in src, \
        "wt-create does not use platform code remotes"
    assert "_code_remotes" in src, "code remote loop missing"
    assert 'git fetch github develop' not in src, \
        "wt-create still hardcodes github/develop fetch"
    print("OK_CODE_REMOTES_GATE")

    # Platform roles must classify github as intake-only in this project.
    out = subprocess.run(
        ["bash", "-c",
         f'source "{ROLES}"; freely_platform_code_remotes "{ROOT}"'],
        capture_output=True, text=True, timeout=20,
    )
    remotes = [x for x in out.stdout.split() if x]
    assert remotes and all(r != "github" for r in remotes), \
        f"github wrongly treated as a code remote: {remotes}"
    print("OK_INTAKE_EXCLUDED")


if __name__ == "__main__":
    main()
