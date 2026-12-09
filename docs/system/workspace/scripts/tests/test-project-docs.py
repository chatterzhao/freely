#!/usr/bin/env python3
"""docs/project-docs capability index + governance-doc consistency
(raw-20261209T032410Z).

Checks:
  AT-001  docs/project-docs/README.md exists and keeps core entry links
  AT-002  every relative path referenced by the README resolves
  AT-003  `project-docs` is findable in AGENTS.md / README.md / CONSTITUTION §5
  AT-004  ibm-framework.md materialises I-* under docs/B2-docs/ (not B1-docs/)
"""
from __future__ import annotations
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
README = ROOT / "docs/project-docs/README.md"
_results: list[tuple[str, bool, str]] = []


def check(name: str, ok: bool, detail: str = "") -> None:
    _results.append((name, ok, detail))
    print(f"  [{'ok' if ok else 'FAIL'}] {name}{(' — ' + detail) if detail else ''}")


txt = README.read_text(encoding="utf-8") if README.is_file() else ""
check("index", README.is_file() and all(k in txt for k in ("QUICKSTART", "PROJECT_INTENT", "skills")))


def _link_targets(text: str) -> set[str]:
    targets: set[str] = set()
    for m in re.finditer(r"\]\(([^)\s]+)\)", text):
        p = m.group(1).split("#", 1)[0]
        if p and not p.startswith(("http:", "https:", "#")):
            targets.add(p)
    for m in re.finditer(r"`([^`]*[/\\][^`]*)`", text):
        p = m.group(1).strip()
        if p.startswith(("http:", "https:", "#", "--", "-")) or p.startswith(("freely ", "python3 ", "git ", "bash ")):
            continue
        targets.add(p)
    return targets


base = README.parent
missing = [p for p in sorted(_link_targets(txt)) if not (base / p).resolve().exists()]
check("links", not missing, f"missing={missing[:8]}" if missing else "")

registered = []
for name, rel in (("AGENTS.md", "AGENTS.md"), ("README.md", "README.md"), ("CONSTITUTION.md", "docs/CONSTITUTION.md")):
    if "project-docs" in (ROOT / rel).read_text(encoding="utf-8"):
        registered.append(name)
need = {"AGENTS.md", "README.md", "CONSTITUTION.md"}
check("registered", set(registered) == need, f"found={registered}")

ibm = (ROOT / "docs/system/workspace/ibm-framework.md").read_text(encoding="utf-8")
bad = "物化到 `docs/B1-docs/`" in ibm
check("materialize_dir", not bad, "found `docs/B1-docs/` materialise" if bad else "")

ok_count = sum(1 for _, ok, _ in _results if ok)
fail_count = len(_results) - ok_count
print(f"SUMMARY: {ok_count} ok, {fail_count} failed")
sys.exit(0 if fail_count == 0 else 1)