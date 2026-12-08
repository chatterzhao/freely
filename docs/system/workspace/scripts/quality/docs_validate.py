#!/usr/bin/env python3
"""Batch-validate doc instances against contracts/doc-schema (raw-20261104T080236Z)."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import doc_schema

ROOT = Path(__file__).resolve().parents[5]


def pre_tests_instances() -> list[Path]:
    return sorted((ROOT / "docs/B2-docs").rglob("verification/pre-tests.md"))


def validate() -> dict:
    passed, failed = [], []
    for path in pre_tests_instances():
        errors = doc_schema.validate_pre_tests(path.read_text(encoding="utf-8", errors="replace"))
        rel = str(path.relative_to(ROOT))
        (failed if errors else passed).append({"path": rel, "errors": errors})
    return {"total": len(passed) + len(failed), "passed": len(passed),
            "failed": len(failed), "failures": failed}


def main() -> int:
    p = argparse.ArgumentParser(description="validate docs against canonical schemas")
    p.add_argument("--json", action="store_true")
    a = p.parse_args()
    result = validate()
    print(json.dumps(result, ensure_ascii=False, indent=2) if a.json else
          f"total={result['total']} passed={result['passed']} failed={result['failed']}")
    # Baseline mode: report, never block (raw-20261104T080236Z acceptance).
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
