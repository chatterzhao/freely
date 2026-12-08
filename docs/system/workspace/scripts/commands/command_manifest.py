#!/usr/bin/env python3
"""Command manifest inventory and coverage (raw-20261104T080251Z).

Every bin/ entry gets a machine-readable manifest under contracts/commands/.
A manifest declares inputs, exit codes, side effects, gate calls, dry-run and
idempotency. `coverage` distinguishes manifest presence from audit status so a
scaffolded manifest can never be mistaken for an audited side-effect contract.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
BIN = ROOT / "bin"
CONTRACTS = ROOT / "contracts/commands"

FIELDS = ("inputs", "exit_codes", "platform_writes", "file_writes",
          "issues_closed", "gates", "dry_run", "idempotency")


def commands() -> list[str]:
    return sorted(p.name for p in BIN.iterdir() if p.is_file() and p.stat().st_mode & 0o111)


def manifest_path(name: str) -> Path:
    return CONTRACTS / f"{name}.yaml"


def read_manifest(name: str) -> dict:
    path = manifest_path(name)
    if not path.is_file():
        return {}
    out: dict = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^([a-z_]+):\s*(.*)$", line)
        if not m:
            continue
        key, value = m.group(1), m.group(2).strip()
        if value in ("true", "false"):
            out[key] = value == "true"
        elif value.startswith("[") and value.endswith("]"):
            out[key] = [x.strip().strip('"\'') for x in value[1:-1].split(",") if x.strip()]
        else:
            out[key] = value.strip('"\'')
    return out


def coverage() -> dict:
    names = commands()
    present = [n for n in names if manifest_path(n).is_file()]
    audited = [n for n in present if read_manifest(n).get("audit_status") == "audited"]
    missing = [n for n in names if n not in present]
    return {
        "total": len(names),
        "manifest_count": len(present),
        "manifest_percent": round(100.0 * len(present) / len(names), 1) if names else 100.0,
        "audited_count": len(audited),
        "audited_percent": round(100.0 * len(audited) / len(names), 1) if names else 100.0,
        "missing": missing,
    }


def scaffold() -> list[str]:
    CONTRACTS.mkdir(parents=True, exist_ok=True)
    created = []
    for name in commands():
        path = manifest_path(name)
        if path.is_file():
            continue
        lines = [
            f"# Manifest for bin/{name} (scaffolded; set audit_status=audited after review)",
            "name: " + name,
            "inputs: []",
            "exit_codes: []",
            "platform_writes: []",
            "file_writes: []",
            "issues_closed: false",
            "gates: []",
            "dry_run: false",
            "idempotency: unknown",
            "audit_status: scaffolded",
            "",
        ]
        path.write_text("\n".join(lines), encoding="utf-8")
        created.append(name)
    return created


def main() -> int:
    p = argparse.ArgumentParser(description="command manifest inventory")
    p.add_argument("--json", action="store_true", help="dump all manifests as JSON")
    p.add_argument("--coverage", action="store_true", help="show coverage summary")
    p.add_argument("--scaffold", action="store_true", help="create missing manifests")
    a = p.parse_args()
    if a.scaffold:
        created = scaffold()
        print(json.dumps({"created": created}, ensure_ascii=False, indent=2))
        return 0
    if a.json:
        print(json.dumps({n: read_manifest(n) for n in commands()}, ensure_ascii=False, indent=2))
        return 0
    print(json.dumps(coverage(), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
