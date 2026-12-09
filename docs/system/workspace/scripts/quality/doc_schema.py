#!/usr/bin/env python3
"""Load canonical doc schemas from contracts/doc-schema/ (raw-20261104T080236Z)."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
SCHEMA_DIR = ROOT / "contracts/doc-schema"


def load_schema(name: str) -> dict:
    path = SCHEMA_DIR / f"{name}.yaml"
    if not path.is_file():
        raise FileNotFoundError(str(path))
    out: dict = {}
    key = None
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        m = re.match(r"^([a-z_]+):\s*(.*)$", line)
        if m:
            key, value = m.group(1), m.group(2).strip()
            if value.startswith("[") and value.endswith("]"):
                out[key] = [x.strip() for x in value[1:-1].split(",") if x.strip()]
            elif not value:
                # raw-20261209T084620Z: a key with no inline value introduces a
                # YAML block sequence; the following `- item` lines append to it.
                out[key] = []
            else:
                out[key] = value
            continue
        if line.startswith("- ") and key:
            out.setdefault(key, [])
            if isinstance(out[key], list):
                out[key].append(line[2:].strip())
    return out


def values(name: str, field: str) -> set[str] | tuple[str, ...]:
    schema = load_schema(name)
    value = schema.get(field, [])
    return set(value) if isinstance(value, list) else value


def validate_pre_tests(text: str) -> list[str]:
    """Validate enum values in a pre-tests.md document; returns human errors."""
    schema = load_schema("pre-tests")
    errors: list[str] = []
    field_to_schema = {
        "surface_kind": "surface_kinds",
        "target_lane": "target_lanes",
        "promotion_gate": "promotion_gates",
        "red-green-status": "red_green_statuses",
        "status": "acceptance_statuses",
    }
    for field, pattern in (
        ("surface_kind", r"^- surface_kind:\s*(\S+)"),
        ("target_lane", r"^- target_lane:\s*(\S+)"),
        ("promotion_gate", r"^- promotion_gate:\s*(\S+)"),
        ("red-green-status", r"^- red-green-status:\s*(\S+)"),
        ("status", r"^- status:\s*(\S+)"),
    ):
        allowed = schema.get(field_to_schema[field], [])
        if not allowed:
            continue
        for found in re.findall(pattern, text, re.M):
            if found not in allowed:
                errors.append(f"{field}: '{found}' not in {sorted(allowed)}")
    return errors
