#!/usr/bin/env python3
"""AT-001: custom-tool-registry.toml merge (raw-20261205T071215Z).

RED on develop baseline: no project-local custom merge, no .example, no gitignore.
"""
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
QUERY = ROOT / "docs/system/workspace/scripts/runtime/tool-registry-query.py"
REGISTRY = ROOT / "docs/system/workspace/tools/tool-registry.toml"
EXAMPLE = ROOT / "docs/system/workspace/tools/tool-registry.toml.example"
GITIGNORE = ROOT / ".gitignore"

ok = 0
fail = 0


def check(name, cond):
    global ok, fail
    if cond:
        ok += 1
        print(f"  [ok] {name}")
    else:
        fail += 1
        print(f"  [FAIL] {name}")


def run_query(project, args):
    env = dict(os.environ)
    env["FREELY_PROJECT"] = str(project)
    home = project / "home"
    home.mkdir(parents=True, exist_ok=True)
    env["HOME"] = str(home)  # isolate ~/.freely override
    return subprocess.run(
        [sys.executable, str(QUERY), str(REGISTRY), *args],
        capture_output=True, text=True, env=env,
    )


def main():
    tmp = Path(tempfile.mkdtemp(prefix="freely-at001-"))
    try:
        # TC1: project-local custom tool appears in --list
        (tmp / "custom-tool-registry.toml").write_text(
            '[demo-acp]\ndisplay_name = "Demo ACP"\n[demo-acp.acp]\nbinary = "demo-acp-bin"\nargs = []\n',
            encoding="utf-8",
        )
        r = run_query(tmp, ["--list"])
        check("TC1 custom [demo-acp] merged into --list", "demo-acp" in (r.stdout or ""))

        # TC2: custom whole-block override wins over system same-name tool
        (tmp / "custom-tool-registry.toml").write_text(
            '[opencode]\ndisplay_name = "CUSTOM-opencode"\n', encoding="utf-8",
        )
        r = run_query(tmp, ["opencode", "display_name"])
        check("TC2 custom whole-block overrides system [opencode]", "CUSTOM-opencode" in (r.stdout or ""))

        # TC3: tracked example exists and documents builtins
        ex = EXAMPLE.read_text(encoding="utf-8") if EXAMPLE.is_file() else ""
        check(
            "TC3 tool-registry.toml.example exists with builtins",
            EXAMPLE.is_file() and all(s in ex for s in ("[claude]", "[codex]", "[opencode]", "[cline]")),
        )

        # TC4: .gitignore ignores the untracked custom file
        gi = GITIGNORE.read_text(encoding="utf-8") if GITIGNORE.is_file() else ""
        check("TC4 .gitignore ignores custom-tool-registry.toml", "custom-tool-registry.toml" in gi)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    print(f"\nSUMMARY: {ok} ok, {fail} failed")
    sys.exit(1 if fail else 0)


if __name__ == "__main__":
    main()