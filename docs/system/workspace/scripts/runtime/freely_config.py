#!/usr/bin/env python3
"""Freely project configuration manager — TOML-only, no config.env."""

from __future__ import annotations

import argparse
import os
import sys
import tomllib
from pathlib import Path
from typing import Any

# ── Config file paths ──────────────────────────────────────────────


def state_dir(project: str) -> Path:
    return Path(project) / ".freely"


def config_toml_path(project: str) -> Path:
    return state_dir(project) / "config.toml"


def global_state_dir() -> Path:
    raw = os.environ.get("FREELY_HOME") or os.environ.get("HOME")
    return Path(raw or "~").expanduser() / ".freely"


def global_config_toml_path() -> Path:
    return global_state_dir() / "config.toml"


# ── Readers ────────────────────────────────────────────────────────


def read_config_toml(project: str) -> dict[str, Any]:
    path = config_toml_path(project)
    if not path.is_file():
        return {}
    with path.open("rb") as f:
        return tomllib.load(f)


def read_config_from_path(path: str) -> dict[str, Any]:
    p = Path(path)
    if not p.is_file():
        return {}
    with p.open("rb") as f:
        return tomllib.load(f)


def read_config(project: str) -> dict[str, Any]:
    return read_config_toml(project)


# ── Shell export output ────────────────────────────────────────────


def _shell_quote(value: Any) -> str:
    """Return a shell-safe double-quoted representation.

    Escapes ``\\``, ``"``, ``$``, and backtick so the result is safe
    to ``eval`` in bash inside double quotes.
    """
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return str(value)
    s = str(value)
    s = s.replace("\\", "\\\\").replace('"', '\\"')
    s = s.replace("$", "\\$").replace("`", "\\`")
    return f'"{s}"'


def toml_to_env(data: dict[str, Any]) -> str:
    lines: list[str] = []
    for key, value in data.items():
        if isinstance(value, dict):
            for sub_key, sub_value in value.items():
                lines.append(f'export {key}_{sub_key}={_shell_quote(sub_value)}')
        else:
            lines.append(f'export {key}={_shell_quote(value)}')
    return "\n".join(lines)


# ── TOML Writer (no tomli_w dependency) ────────────────────────────


def _toml_quote(value: Any) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return str(value)
    if isinstance(value, (list, tuple)):
        return "[" + ", ".join(_toml_quote(item) for item in value) + "]"
    s = str(value)
    # raw-20261210T082916Z: escape control characters too, otherwise a value
    # containing a newline produces invalid TOML that tomllib rejects.
    s = (s.replace("\\", "\\\\").replace('"', '\\"')
           .replace("\n", "\\n").replace("\r", "\\r").replace("\t", "\\t"))
    return f'"{s}"'


def dict_to_toml(data: dict[str, Any], comments: dict[str, str] | None = None) -> str:
    """Serialize a dict to TOML text.

    Flat keys are emitted first, then each ``[section]`` block, so
    flat keys appended after a section (e.g. by upsert) are not
    absorbed into the preceding table.
    """
    lines: list[str] = []
    flat_keys = [(k, v) for k, v in data.items() if not isinstance(v, dict)]
    sections = [(k, v) for k, v in data.items() if isinstance(v, dict)]

    for key, value in flat_keys:
        if comments and key in comments:
            for cl in comments[key].split("\n"):
                lines.append(f"# {cl}")
        lines.append(f'{key} = {_toml_quote(value)}')

    for key, value in sections:
        if comments and key in comments:
            for cl in comments[key].split("\n"):
                lines.append(f"# {cl}")
        lines.append("")
        lines.append(f"[{key}]")
        for sub_key, sub_value in value.items():
            lines.append(f'{sub_key} = {_toml_quote(sub_value)}')

    lines.append("")
    return "\n".join(lines)


def write_config_toml(project: str, data: dict[str, Any]) -> None:
    path = config_toml_path(project)
    path.parent.mkdir(parents=True, exist_ok=True)
    # raw-20261210T082916Z: the old unconditional write above made every
    # upsert wipe the annotated template before the branch below could seed
    # it. Write once, only in the branch that needs it.
    if not data:
        # raw-20261209T065642Z: a bare init-toml must not drop the annotated
        # example (platform/role documentation); seed from the template.
        template = Path(__file__).resolve().parents[5] / "templates" / "config.toml.example"
        if template.is_file():
            path.write_text(template.read_text(encoding="utf-8"), encoding="utf-8")
        else:
            path.write_text("", encoding="utf-8")
    else:
        path.write_text(dict_to_toml(data), encoding="utf-8")


def upsert_config_toml(project: str, key: str, value: str) -> None:
    """Set one key without rewriting the file (preserves template comments).

    raw-20261210T082916Z: init upserts six keys into the annotated template;
    a full dict_to_toml rewrite dropped all 211 comment lines and any values
    the operator had edited. Edit the single line in place instead.
    """
    path = config_toml_path(project)
    path.parent.mkdir(parents=True, exist_ok=True)
    rendered = f"{key} = {_toml_quote(value)}"
    if not path.is_file():
        path.write_text(rendered + "\n", encoding="utf-8")
        return
    lines = path.read_text(encoding="utf-8").splitlines()
    for idx, line in enumerate(lines):
        stripped = line.lstrip()
        if stripped.startswith(key + "=") or stripped.startswith(key + " "):
            lines[idx] = rendered
            break
    else:
        lines.append(rendered)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


# ── CLI ────────────────────────────────────────────────────────────


def cmd_toml2env(args: argparse.Namespace) -> None:
    if args.file:
        data = read_config_from_path(args.file)
    else:
        data = read_config(args.project)
    if not data:
        sys.exit(1)
    print(toml_to_env(data))


def cmd_init_toml(args: argparse.Namespace) -> None:
    data: dict[str, Any] = {}
    if args.from_stdin:
        for line in sys.stdin.read().splitlines():
            line = line.strip()
            if not line or "=" not in line:
                continue
            key, val = line.split("=", 1)
            data[key.strip()] = val.strip()
    elif args.values:
        for item in args.values:
            if "=" not in item:
                continue
            key, val = item.split("=", 1)
            data[key.strip()] = val.strip()
    path = config_toml_path(args.project)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(dict_to_toml(data), encoding="utf-8")
    print(f"wrote: {path}")


def cmd_upsert(args: argparse.Namespace) -> None:
    upsert_config_toml(args.project, args.key, args.value)


def cmd_print(args: argparse.Namespace) -> None:
    data = read_config(args.project)
    if not data:
        sys.exit(1)
    for key, value in data.items():
        if isinstance(value, dict):
            for sub_key, sub_value in value.items():
                print(f'{key}.{sub_key} = {_toml_quote(sub_value)}')
        else:
            print(f'{key} = {_toml_quote(value)}')


def _resolve_dotted(data: dict[str, Any], dotted_key: str) -> Any | None:
    """Resolve a dotted key like ``section.subkey`` or a top-level ``key``.

    Returns the value or ``None`` if any segment is missing.
    """
    parts = dotted_key.split(".")
    current: Any = data
    for part in parts:
        if isinstance(current, dict) and part in current:
            current = current[part]
        else:
            return None
    return current


def cmd_get(args: argparse.Namespace) -> None:
    data = read_config(args.project)
    if not data:
        sys.exit(1)
    value = _resolve_dotted(data, args.key)
    if value is None:
        sys.exit(1)
    # Print raw value: strings as-is, bools/int as their natural representation.
    print(value)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Freely project configuration manager"
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_toml2env = sub.add_parser("toml2env", help="Output config as shell exports")
    p_toml2env.add_argument("--project", default=".", help="Project root path")
    p_toml2env.add_argument(
        "--file", help="Config file path (bypasses project detection)"
    )

    p_init = sub.add_parser("init-toml", help="Generate config.toml")
    p_init.add_argument("--project", default=".", help="Project root path")
    p_init.add_argument(
        "--value", dest="values", action="append", help="KEY=VALUE pairs"
    )
    p_init.add_argument(
        "--from-stdin", action="store_true", help="Read KEY=VALUE lines from stdin"
    )

    p_upsert = sub.add_parser("upsert", help="Upsert a config key")
    p_upsert.add_argument("--project", default=".", help="Project root path")
    p_upsert.add_argument("--key", required=True, help="Config key")
    p_upsert.add_argument("--value", required=True, help="Config value")

    p_print = sub.add_parser("print", help="Print config as key=value lines")
    p_print.add_argument("--project", default=".", help="Project root path")

    p_get = sub.add_parser("get", help="Get a single config value by key")
    p_get.add_argument("--project", default=".", help="Project root path")
    p_get.add_argument("--key", required=True, help="Config key (dotted, e.g. acp.binary)")

    args = parser.parse_args()

    if args.command == "toml2env":
        cmd_toml2env(args)
    elif args.command == "init-toml":
        cmd_init_toml(args)
    elif args.command == "upsert":
        cmd_upsert(args)
    elif args.command == "print":
        cmd_print(args)
    elif args.command == "get":
        cmd_get(args)


if __name__ == "__main__":
    main()
