#!/usr/bin/env python3
"""Validate first-hop entry links (raw-20261104T080047Z)."""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
ENTRY = ROOT / "docs/QUICKSTART.md"


def check() -> dict:
    if not ENTRY.is_file():
        return {"ok": False, "reason": "missing entry doc"}
    text = ENTRY.read_text(encoding="utf-8")
    links = sorted(set(re.findall(r"\]\(([^)]+)\)", text)))
    broken = []
    for link in links:
        if "://" in link:
            continue
        target = ENTRY.parent / link.split("#")[0]
        if not target.exists():
            broken.append(link)
    return {"ok": not broken and len(text.splitlines()) <= 80,
            "lines": len(text.splitlines()), "links": links, "broken": broken}


if __name__ == "__main__":
    print(json.dumps(check(), ensure_ascii=False, indent=2))
