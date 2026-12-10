#!/usr/bin/env python3
"""Preflight Python runtime dependencies before task-source-scan.

raw-20261210T111822Z: the scan entry used to launch task-lifecycle-scan.py
directly. On a clean machine the bare `import yaml` at that script's top level
leaked a raw ModuleNotFoundError traceback. This helper reuses the single
source of truth (requirements.txt + check_python_deps.py) and renders either an
actionable human hint or a structured JSON error, so callers can fail fast.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

_COMMANDS_DIR = Path(__file__).resolve().parents[1] / "commands"
if str(_COMMANDS_DIR) not in sys.path:
    sys.path.insert(0, str(_COMMANDS_DIR))

import check_python_deps  # noqa: E402

INSTALL_HINT = "python3 -m pip install -r requirements.txt"


def preflight() -> dict:
    """Return a structured dependency check result for the scan entry."""
    result = check_python_deps.check()
    if result["ok"]:
        return {"ok": True, "missing": [], "install_hint": INSTALL_HINT}
    return {
        "ok": False,
        "missing": result["missing"],
        "install_hint": INSTALL_HINT,
        "error": "missing Python runtime dependencies",
    }


def main(argv: list[str] | None = None) -> int:
    argv = list(argv) if argv is not None else sys.argv[1:]
    emit_json = "--json" in argv
    payload = preflight()
    if emit_json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    elif not payload["ok"]:
        print("[ERROR] task-source-scan: missing Python runtime dependencies:",
              file=sys.stderr)
        for item in payload["missing"]:
            print(f"  - {item['package']} (module: {item['module']})",
                  file=sys.stderr)
        print(f"Install with: {payload['install_hint']}", file=sys.stderr)
    return 0 if payload["ok"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
