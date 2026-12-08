#!/usr/bin/env python3
"""Check declared Python runtime deps (raw-20261208T152209Z)."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
REQUIREMENTS = ROOT / "requirements.txt"
IMPORT_MAP = {"a2a-sdk": "a2a", "PyYAML": "yaml"}


def declared() -> list[str]:
    if not REQUIREMENTS.is_file():
        return []
    return [line.strip() for line in REQUIREMENTS.read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.startswith("#")]


def check() -> dict:
    packages = declared()
    missing_files = []
    for pkg in packages:
        name = pkg.split("[")[0].strip()
        module = IMPORT_MAP.get(name, name)
        if importlib.util.find_spec(module) is None:
            missing_files.append({"package": pkg, "module": module})
    return {"requirements": str(REQUIREMENTS.relative_to(ROOT)),
            "declared": packages, "missing": missing_files,
            "ok": bool(packages) and not missing_files}


if __name__ == "__main__":
    print(json.dumps(check(), ensure_ascii=False, indent=2))
