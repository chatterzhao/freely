#!/usr/bin/env python3
"""AT-001: ACP tool-config overlay (raw-20261205T071215Z).

Effective registry for `tool-registry-query.py` is layered, later wins,
**whole-`[tool]`-block** overwrite (NOT a deep merge):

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


def run(project: Path, home: Path, args, *, cwd=None, project_env=True):
    env = dict(os.environ)
    if project_env:
        env["FREELY_PROJECT"] = str(project)
    else:
        env.pop("FREELY_PROJECT", None)
    env["HOME"] = str(home)
    return subprocess.run(
        [sys.executable, str(QUERY), str(REGISTRY), *args],
        capture_output=True, text=True, env=env,
        cwd=str(cwd) if cwd else None,
    )


def list_tools(project: Path, home: Path, **kw):
    r = run(project, home, ["--list"], **kw)
    return r.returncode, set(r.stdout.split())


def field(project: Path, home: Path, tool: str, key: str, **kw):
    r = run(project, home, [tool, key], **kw)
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

        # TC10: nested sub-table from project overlay is readable
        proj, home = base / "p10", base / "h10"
        write(proj / ".freely" / "acp-tool-config.toml",
              '[demo-acp]\ndisplay_name = "Demo"\n[demo-acp.acp]\nbinary = "demo-bin"\n')
        rc, val = field(proj, home, "demo-acp", "acp.binary")
        check("TC10 nested [demo-acp.acp].binary readable", rc == 0 and val == "demo-bin",
              f"val={val!r}")

        # TC2: whole-`[tool]`-block override of a system tool
        proj, home = base / "p2", base / "h2"
        write(proj / ".freely" / "acp-tool-config.toml",
              '[opencode]\ndisplay_name = "PROJECT-opencode"\n')
        rc, val = field(proj, home, "opencode", "display_name")
        check("TC2 project whole-block overrides system [opencode]",
              rc == 0 and val == "PROJECT-opencode", f"val={val!r}")
        # TC2b: whole-block means system-only fields are GONE, not deep-merged
        rc, val = field(proj, home, "opencode", "binary_resolution")
        check("TC2b whole-block drops system-only field (not deep merge)",
              rc != 0 and val == "", f"rc={rc} val={val!r}")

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

        # TC11: --keys works through the overlay (nested subtable surfaces)
        proj, home = base / "p11", base / "h11"
        write(proj / ".freely" / "acp-tool-config.toml",
              '[demo-acp]\ndisplay_name = "Demo"\n[demo-acp.acp]\nbinary = "b"\n')
        r = run(proj, home, ["demo-acp", "--keys"])
        keys = set(r.stdout.split())
        check("TC11 --keys lists overlay tool's keys",
              r.returncode == 0 and {"acp", "display_name"} <= keys, f"keys={sorted(keys)}")

        # TC12: top-level `_`-prefixed key is skipped, other tools still merge, no crash
        proj, home = base / "p12", base / "h12"
        write(proj / ".freely" / "acp-tool-config.toml",
              '_meta = "internal"\n[extra-acp]\ndisplay_name = "Extra"\n')
        rc, tools = list_tools(proj, home)
        check("TC12 `_`-prefixed key skipped, [extra-acp] still merged",
              rc == 0 and "extra-acp" in tools and "_meta" not in tools,
              f"rc={rc} tools={sorted(tools)}")

        # TC13: cwd-ancestor .freely discovery (no FREELY_PROJECT env)
        proj, home = base / "p13", base / "h13"
        write(proj / ".freely" / "acp-tool-config.toml",
              '[cwd-acp]\ndisplay_name = "Cwd"\n')
        nested = proj / "sub" / "deep"
        nested.mkdir(parents=True)
        rc, tools = list_tools(proj, home, cwd=nested, project_env=False)
        check("TC13 cwd-ancestor .freely discovery (no FREELY_PROJECT)",
              rc == 0 and "cwd-acp" in tools, f"rc={rc} tools={sorted(tools)}")

        # TC14: multi-element acp.args must be space-separated (raw-20261209T080618Z)
        proj, home = base / "p14", base / "h14"
        write(proj / ".freely" / "acp-tool-config.toml",
              '[qoder]\n[qoder.acp]\nargs = ["--acp", "--dangerously-skip-permissions"]\n')
        rc, val = field(proj, home, "qoder", "acp.args")
        check("TC14 multi-element acp.args output is space-separated",
              rc == 0 and val == "--acp --dangerously-skip-permissions",
              f"val={val!r}")
        check("TC14 multi-element acp.args splits into 2 argv",
              rc == 0 and val.split() == ["--acp", "--dangerously-skip-permissions"],
              f"argv={val.split()!r}")

        # TC15: single-element acp.args unchanged (regression guard)
        rc, val = field(proj, home, "opencode", "acp.args")
        check("TC15 single-element acp.args unchanged (opencode)",
              rc == 0 and val == "acp", f"val={val!r}")
        rc, val = field(proj, home, "cline", "acp.args")
        check("TC15 single-element acp.args unchanged (cline)",
              rc == 0 and val == "--acp", f"val={val!r}")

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