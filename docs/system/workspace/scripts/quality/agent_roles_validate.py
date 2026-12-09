#!/usr/bin/env python3
"""Validate agent-roles.toml against contracts/agents/roles.schema.yaml.

Fail-closed: a missing field, wrong type, empty skill list, or malformed
role/skill name is an error. No default role fallback (raw-20261104T080139Z).
"""
from __future__ import annotations
import re
import sys
import tomllib
from pathlib import Path
import yaml


def validate(roles_path: Path, schema_path: Path) -> dict:
    errors: list[str] = []
    if not schema_path.is_file():
        return {"ok": False, "errors": [f"missing schema: {schema_path}"]}
    if not roles_path.is_file():
        return {"ok": False, "errors": [f"missing roles: {roles_path}"]}
    schema = yaml.safe_load(schema_path.read_text(encoding="utf-8")) or {}
    try:
        with roles_path.open("rb") as fh:
            roles = tomllib.load(fh)
    except Exception as exc:
        return {"ok": False, "errors": [f"cannot parse TOML: {exc}"]}
    required = schema.get("required_top_level_fields", [])
    role_re = re.compile(schema.get("constraints", {}).get("role_name_pattern", r"^.+$"))
    skill_re = re.compile(schema.get("constraints", {}).get("skill_name_pattern", r"^.+$"))
    min_items = int(schema.get("constraints", {}).get("skills_min_items", 1))
    for role, card in roles.items():
        if not isinstance(card, dict):
            errors.append(f"{role}: not a table")
            continue
        if not role_re.match(role):
            errors.append(f"{role}: malformed role name")
        for field in required:
            if field not in card:
                errors.append(f"{role}: missing field {field}")
        name = card.get("name")
        desc = card.get("description")
        skills = card.get("skills")
        if name is not None and not isinstance(name, str):
            errors.append(f"{role}.name: not a string")
        if desc is not None and not isinstance(desc, str):
            errors.append(f"{role}.description: not a string")
        if skills is not None:
            if not isinstance(skills, list) or not all(isinstance(s, str) for s in skills):
                errors.append(f"{role}.skills: not a list of strings")
            elif len(skills) < min_items:
                errors.append(f"{role}.skills: fewer than {min_items} items")
            else:
                for s in skills:
                    if not skill_re.match(s):
                        errors.append(f"{role}.skills: malformed skill name {s}")
    return {"ok": not errors, "errors": errors,
            "details": {"role_count": len(roles), "roles": sorted(roles)}}


def main() -> int:
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    result = validate(root / "docs/system/workspace/agents/agent-roles.toml",
                      root / "contracts/agents/roles.schema.yaml")
    import json
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
