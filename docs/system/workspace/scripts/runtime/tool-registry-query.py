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


def _resolve_registry(registry_path: str) -> dict:
    """Load registry with file priority: ~/.freely/tool-registry.toml > system."""
    data = _load_toml(registry_path)

    # Check for user override: ~/.freely/tool-registry.toml
    user_path = os.path.expanduser("~/.freely/tool-registry.toml")
    if os.path.isfile(user_path) and registry_path.endswith('.toml'):
        try:
            user_data = _load_toml(user_path)
            data = _merge_registries(data, user_data)
        except Exception:
            pass  # user file corrupt → use system only

    # Project-local custom overlay (git-untracked). Precedence:
    # system < ~/.freely(home) < project custom. Whole-block; custom wins.
    if registry_path.endswith('.toml'):
        project_root = os.environ.get("FREELY_PROJECT") or os.getcwd()
        custom_path = os.path.join(project_root, "custom-tool-registry.toml")
        if os.path.isfile(custom_path):
            try:
                custom_data = _load_toml(custom_path)
                data = _merge_registries(data, custom_data)
            except Exception:
                pass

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
            print(",".join(str(v) for v in value))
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
