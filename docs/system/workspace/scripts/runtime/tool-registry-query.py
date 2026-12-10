#!/usr/bin/env python3
"""Tool registry query helper. Reads tool-registry.toml and outputs values for bash.

Usage:
  python3 tool-registry-query.py <registry-path> <tool> dot.path.to.field
  python3 tool-registry-query.py <registry-path> <tool> --keys  (list top-level keys)
  python3 tool-registry-query.py <registry-path> --list          (list all tool names)

File priority:
  If <registry-path> is a .toml file, also checks ~/.freely/tool-registry.toml.
  User keys override system keys (shallow merge per tool section).

Examples:
  python3 tool-registry-query.py tool-registry.toml codex acp.binary
  # → codex-acp

  python3 tool-registry-query.py tool-registry.toml opencode permission.mechanism
  # → env_var
"""

import os
import sys
from pathlib import Path


def _load_toml(path: str) -> dict:
    """Load a TOML file, returning dict of tool sections."""
    import tomllib
    with open(path, 'rb') as f:
        return tomllib.load(f)


def _merge_registries(system: dict, user: dict) -> dict:
    """Merge user registry over system registry. User tool keys override system."""
    merged = dict(system)
    for key, value in user.items():
        if key.startswith('_'):
            continue
        merged[key] = value  # user overrides entire tool section
    return merged


def _find_project_root(registry_path: str, project: str | None = None) -> str:
    """Project root for locating .freely/acp-tool-config.toml.

    Precedence: FREELY_PROJECT > explicit ``project`` > nearest ancestor of cwd
    holding .freely/ > cwd. Callers that already know the target project (e.g.
    harness-status --project) must pass it so validators and runtime resolve
    the same overlay regardless of the caller's working directory.
    """
    env = os.environ.get("FREELY_PROJECT")
    if env:
        return env
    if project:
        return os.path.abspath(project)
    cur = os.getcwd()
    while True:
        if os.path.isdir(os.path.join(cur, ".freely")):
            return cur
        parent = os.path.dirname(cur)
        if parent == cur:
            break
        cur = parent
    return os.getcwd()


def _overlay(data: dict, path: str) -> dict:
    """Merge one user overlay file over data (whole [tool] block; corrupt file skipped)."""
    if not os.path.isfile(path):
        return data
    try:
        return _merge_registries(data, _load_toml(path))
    except Exception:
        return data


def _resolve_registry(registry_path: str, project: str | None = None) -> dict:
    """Load the effective registry.

    Precedence (later layer wins, whole `[tool]` block):
        system tool-registry.toml
        < ~/.freely/tool-registry.toml         (legacy home override, compat)
        < ~/.freely/acp-tool-config.toml       (home user config)
        < <root>/.freely/acp-tool-config.toml  (project user config)

    ``project`` is the explicitly targeted project root; when given, the
    project overlay is read from it even if the caller's cwd differs.
    """
    data = _load_toml(registry_path)
    if not registry_path.endswith(".toml"):
        return data
    home = os.path.expanduser("~")
    overlays = [
        os.path.join(home, ".freely", "tool-registry.toml"),
        os.path.join(home, ".freely", "acp-tool-config.toml"),
        os.path.join(_find_project_root(registry_path, project), ".freely", "acp-tool-config.toml"),
    ]
    for path in overlays:
        data = _overlay(data, path)
    return data


def _get(obj, path: str):
    """Get nested dict value by dot path."""
    parts = path.split(".")
    for part in parts:
        if isinstance(obj, dict) and part in obj:
            obj = obj[part]
        else:
            return None
    return obj


def main():
    # Windows text-mode stdout would emit CRLF; bash callers `read` these lines
    # verbatim and treat the trailing \r as part of the tool name.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(newline="\n")
    if len(sys.argv) < 2:
        print("Usage: tool-registry-query.py <registry> <tool> [field] | --list | <tool> --keys", file=sys.stderr)
        sys.exit(1)

    registry_path = sys.argv[1]
    if not os.path.isfile(registry_path):
        print(f"ERROR: registry file not found: {registry_path}", file=sys.stderr)
        sys.exit(1)

    data = _resolve_registry(registry_path)

    if len(sys.argv) == 3 and sys.argv[2] == "--list":
        for name in sorted(data):
            if not name.startswith("_"):
                print(name)
        return

    # raw-20261209T080757Z: resolve a slot's base_tool against the effective
    # (overlay-layered) registry, replacing hardcoded [a-z]+ parsing.
    if len(sys.argv) == 4 and sys.argv[2] == "--base-tool":
        _runtime_dir = str(Path(__file__).resolve().parent)
        if _runtime_dir not in sys.path:
            sys.path.insert(0, _runtime_dir)
        from slot_base_tool import resolve_base_tool
        print(resolve_base_tool(sys.argv[3], data))
        return

    tool = sys.argv[2]

    # Resolve alias
    if tool in data.get("_aliases", {}):
        tool = data["_aliases"][tool]

    if tool not in data:
        print(f"ERROR: tool '{tool}' not in registry", file=sys.stderr)
        sys.exit(1)

    tool_data = data[tool]

    if len(sys.argv) == 4 and sys.argv[3] == "--keys":
        for k in sorted(tool_data):
            print(k)
        return

    if len(sys.argv) >= 4:
        field = sys.argv[3]
        value = _get(tool_data, field)

        if isinstance(value, bool):
            print("true" if value else "false")
        elif isinstance(value, list):
            # raw-20261209T080618Z: both consumers split on whitespace
            # (freely's `read -ra`, acp-bridge.py's `.split()`). Join with
            # spaces so multi-element acp.args reach the ACP server as
            # separate argv instead of one comma-glued illegal argument.
            print(" ".join(str(v) for v in value))
        elif value is None:
            print("")
            sys.exit(1)
        else:
            print(value)
    else:
        import json
        print(json.dumps(tool_data, indent=2))


if __name__ == "__main__":
    main()
