#!/usr/bin/env python3
"""Bind the dev-loop skill's progress example to the gate's path predicate."""
import argparse
import importlib.machinery
import importlib.util
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
GATE_PATH = ROOT / "docs/system/workspace/scripts/quality/governance-merge-gate"
SKILL_PATH = ROOT / "docs/system/workspace/skills/freely-dev-loop-execution/SKILL.md"

CANONICAL_EXAMPLE = (
    "docs/B2-docs/gate/progress-artifact-binding/raw-20261206T080153Z/"
    "progress/p-I-20261206T080153Z-A.md"
)
LEGACY_EXAMPLE = "docs/B2-docs/ibm/_legacy-progress/raw-20261206T064906Z/p-I-20261206T064906Z-A.md"


def load_gate():
    loader = importlib.machinery.SourceFileLoader("governance_merge_gate_contract", str(GATE_PATH))
    spec = importlib.util.spec_from_loader(loader.name, loader)
    if spec is None or spec.loader is None:
        raise AssertionError(f"cannot load gate module: {GATE_PATH}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def case_contract(gate) -> None:
    is_progress_path = getattr(gate, "is_progress_path")
    assert is_progress_path(CANONICAL_EXAMPLE), "canonical issue-colocated progress must be recognized"
    assert is_progress_path(LEGACY_EXAMPLE), "legacy progress must remain readable"
    assert not is_progress_path("docs/B2-docs/gate/p-I-20261206T080153Z-A.md"), (
        "old epic-level skill path must not be silently accepted"
    )
    assert not is_progress_path("docs/progress/sample/p-sample.md"), (
        "arbitrary docs/progress path must not be accepted"
    )
    print("OK: contract")


def case_skill(gate) -> None:
    text = SKILL_PATH.read_text(encoding="utf-8")
    match = re.search(
        r"docs/B2-docs/[^\s`]+/raw-[^\s`]+/progress/p-I-[^\s`]+\.md",
        text,
    )
    assert match, "dev-loop skill must document the canonical issue-colocated progress path"
    example = match.group(0).rstrip(".,;)")
    assert gate.is_progress_path(example), (
        f"skill example {example!r} is not recognized by governance-merge-gate"
    )
    print("OK: skill-aligned")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--case", choices=["contract", "skill", "all"], default="all")
    args = parser.parse_args()
    gate = load_gate()
    if args.case in ("contract", "all"):
        case_contract(gate)
    if args.case in ("skill", "all"):
        case_skill(gate)
    return 0


if __name__ == "__main__":
    sys.exit(main())
