#!/usr/bin/env python3
"""Check command usage examples against canonical signatures (raw-20261104T080243Z)."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]

# Canonical signatures; a doc example must not use a retired form.
STALE_PATTERNS = {
    "feedback --repo": re.compile(r"freely\s+feedback\s+--repo\b"),
    "wt-create bare --kind": re.compile(r"freely\s+wt-create\s+--kind\b"),
    "wt-close <branch>": re.compile(r"freely\s+wt-close\s+<branch>"),
}

SURFACES = [
    "AGENTS.md",
    "docs/system/workspace/commands.md",
    "docs/system/workspace/three-loop-capability-lifecycle.md",
    "docs/system/workspace/skills/freely-workflow-guarded-execution/SKILL.md",
    "docs/system/workspace/hooks/reference-transaction.sh",
]


def check() -> dict:
    hits = []
    for rel in SURFACES:
        path = ROOT / rel
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        for name, pattern in STALE_PATTERNS.items():
            for line_no, line in enumerate(text.splitlines(), 1):
                if pattern.search(line):
                    hits.append({"surface": rel, "line": line_no,
                                 "pattern": name, "text": line.strip()[:160]})
    return {"surfaces": len(SURFACES), "stale_count": len(hits), "hits": hits}


def main() -> int:
    p = argparse.ArgumentParser(description="check command usage in doc surfaces")
    p.add_argument("--json", action="store_true")
    a = p.parse_args()
    result = check()
    print(json.dumps(result, ensure_ascii=False, indent=2) if a.json else
          f"surfaces={result['surfaces']} stale={result['stale_count']}")
    return 0  # baseline report, never block


if __name__ == "__main__":
    raise SystemExit(main())
