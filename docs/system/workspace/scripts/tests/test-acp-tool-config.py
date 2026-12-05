#!/usr/bin/env python3
"""AT-001: ACP tool-config overlay (raw-20261205T071215Z).

Effective registry for `tool-registry-query.py` is layered, later wins,
whole-`[tool]`-block merge:

    system tool-registry.toml
      <- ~/.freely/tool-registry.toml         (legacy, compat)
      <- ~/.freely/acp-tool-config.toml       (home)
      <- <root>/.freely/acp-tool-config.toml  (project, highest)

RED on the develop baseline: no acp-tool-config overlay at all (only the
legacy ~/.freely/tool-registry.toml home override exists).

Each case isolates HOME + FREELY_PROJECT into its own temp dir, so the real
~/.freely is never read or polluted. Override the query script under test with
FREELY_TRQ_PATH (used by the RED harness against a baseline tree).
"""
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
QUERY = Path(
    os.environ.get("FREELY_TRQ_PATH")
    or (ROOT / "docs/system/workspace/scripts/runtime/tool-registry-query.py")
)
REGISTRY = ROOT / "docs/system/workspace/tools/tool-registry.toml"
EXAMPLE = ROOT / "docs/system/workspace/tools/tool-registry.toml.example"
GITIGNORE = ROOT / ".gitignore"
SYSTEM_TOOLS = {"claude", "codex", "opencode", "cline"}

ok = 0
fail = 0


def check(name, cond, detail=""):
    global ok, fail
    if cond:
        ok += 1
        print(f"  [ok] {name}")
    else:
        fail += 1
        print(f"  [FAIL] {name}" + (f" :: {detail}" if detail else ""))


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def run(project: Path, home: Path, args):
    env = dict(os.environ)
    env["FREELY_PROJECT"] = str(project)
    env["HOME"] = str(home)
    return subprocess.run(
        [sys.executable, str(QUERY), str(REGISTRY), *args],
        capture_output=True, text=True, env=env,
    )


def list_tools(project: Path, home: Path):
    r = run(project, home, ["--list"])
    return r.returncode, set(r.stdout.split())


def field(project: Path, home: Path, tool: str, key: str):
    r = run(project, home, [tool, key])
    return r.returncode, r.stdout.strip()


def main() -> int:
    base = Path(tempfile.mkdtemp(prefix="freely-at001-"))
    try:
        # TC1: project <root>/.freely/acp-tool-config.toml adds a brand-new tool
        proj, home = base / "p1", base / "h1"
        write(proj / ".freely" / "acp-tool-config.toml",
              '[demo-acp]\ndisplay_name = "Demo"\n')
        rc, tools = list_tools(proj, home)
        check("TC1 project .freely adds [demo-acp]", rc == 0 and "demo-acp" in tools,
              f"rc={rc} tools={sorted(tools)}")
        rc2, val = field(proj, home, "demo-acp", "display_name")
        check("TC1b project tool field readable", rc2 == 0 and val == "Demo", f"val={val!r}")

        # TC2: whole-`[tool]`-block override of a system tool
        proj, home = base / "p2", base / "h2"
        write(proj / ".freely" / "acp-tool-config.toml",
              '[opencode]\ndisplay_name = "PROJECT-opencode"\n')
        rc, val = field(proj, home, "opencode", "display_name")
        check("TC2 project whole-block overrides system [opencode]",
              rc == 0 and val == "PROJECT-opencode", f"val={val!r}")

        # TC3: home ~/.freely/acp-tool-config.toml adds a tool
        proj, home = base / "p3", base / "h3"
        write(home / ".freely" / "acp-tool-config.toml",
              '[home-acp]\ndisplay_name = "Home"\n')
        rc, tools = list_tools(proj, home)
        check("TC3 home ~/.freely adds [home-acp]", rc == 0 and "home-acp" in tools,
              f"rc={rc} tools={sorted(tools)}")

        # TC4: precedence project > home > system
        proj, home = base / "p4", base / "h4"
        write(home / ".freely" / "acp-tool-config.toml",
              '[shared]\ndisplay_name = "HOME-val"\n'
              '[opencode]\ndisplay_name = "HOME-opencode"\n')
        write(proj / ".freely" / "acp-tool-config.toml",
              '[shared]\ndisplay_name = "PROJECT-val"\n')
        rc, val = field(proj, home, "shared", "display_name")
        check("TC4 project beats home for a shared tool",
              rc == 0 and val == "PROJECT-val", f"val={val!r}")
        rc, val = field(proj, home, "opencode", "display_name")
        check("TC4b home beats system where project is silent",
              rc == 0 and val == "HOME-opencode", f"val={val!r}")

        # TC5: legacy ~/.freely/tool-registry.toml still merged (compat, no regression)
        proj, home = base / "p5", base / "h5"
        write(home / ".freely" / "tool-registry.toml",
              '[legacy-acp]\ndisplay_name = "Legacy"\n')
        rc, tools = list_tools(proj, home)
        check("TC5 legacy ~/.freely/tool-registry.toml still merged",
              rc == 0 and "legacy-acp" in tools, f"tools={sorted(tools)}")

        # TC6: malformed overlay is skipped gracefully (no crash, system intact)
        proj, home = base / "p6", base / "h6"
        write(proj / ".freely" / "acp-tool-config.toml", "this is = not valid toml [[[")
        rc, tools = list_tools(proj, home)
        check("TC6 corrupt project overlay skipped (no crash, system intact)",
              rc == 0 and SYSTEM_TOOLS <= tools, f"rc={rc} tools={sorted(tools)}")

        # TC7: no overlay anywhere -> exactly the system tools (no regression)
        proj, home = base / "p7", base / "h7"
        rc, tools = list_tools(proj, home)
        check("TC7 no overlay == system tools only",
              rc == 0 and SYSTEM_TOOLS <= tools
              and not ({"demo-acp", "home-acp", "legacy-acp"} & tools),
              f"tools={sorted(tools)}")

        # TC8: shipped reference template present + documents every builtin
        ex = EXAMPLE.read_text(encoding="utf-8") if EXAMPLE.is_file() else ""
        check("TC8 tool-registry.toml.example exists with builtins",
              EXAMPLE.is_file() and all(f"[{t}]" in ex for t in SYSTEM_TOOLS))

        # TC9: user config is untracked -> .freely/ must be gitignored
        gi = GITIGNORE.read_text(encoding="utf-8") if GITIGNORE.is_file() else ""
        check("TC9 .gitignore covers .freely/ (user config untracked)", ".freely/" in gi)

    finally:
        shutil.rmtree(base, ignore_errors=True)

    print(f"\nSUMMARY: {ok} ok, {fail} failed")
    return 1 if fail else 0


if __name__ == "__main__":
    sys.exit(main())