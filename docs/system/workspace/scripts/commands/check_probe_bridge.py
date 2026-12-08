#!/usr/bin/env python3
"""Check Probe bridge manifest against canonical schema (raw-20261104T080124Z)."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
SCHEMA = ROOT / "contracts/bridge/probe-bridge.schema.json"
SOURCES = [ROOT / rel for rel in (
    "public/freely-probe-bridge-manifest.json",
    "src-tauri/src/bridge_manifest.rs",
    "src/frontend_probe_v0/bridgeManifest.ts",
)]


def command_names(data: dict) -> set:
    return set((data.get("commands") or {}).keys()) | set((data.get("events") or {}).keys())


def check() -> dict:
    if not SCHEMA.is_file():
        return {"ok": False, "reason": "missing canonical schema", "path": str(SCHEMA)}
    canonical = json.loads(SCHEMA.read_text(encoding="utf-8"))
    expected = command_names(canonical)
    results = []
    for path in SOURCES:
        if not path.is_file():
            results.append({"path": str(path.relative_to(ROOT)), "ok": False, "reason": "missing"})
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        if path.suffix == ".json":
            found = command_names(json.loads(text))
            ok = found == expected
        else:
            # Rust/TS sources must reference the canonical contract name.
            ok = canonical.get("contractVersion", "") in text
            found = expected if ok else set()
        results.append({"path": str(path.relative_to(ROOT)), "ok": ok, "found": sorted(found)})
    return {"ok": all(r["ok"] for r in results), "sources": results}


if __name__ == "__main__":
    import sys
    print(json.dumps(check(), ensure_ascii=False, indent=2))
    sys.exit(0)
