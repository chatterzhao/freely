#!/usr/bin/env python3
"""AT-401..AT-406 — raw-20261204T120324Z / #4833.

GATE 1b demands that every touched issue document's timestamp match the branch
key. A branch that repairs a *historical terminal* raw (issue #4833) matches no
such document, so the repair deadlocks: the governance-only escape hatch
forbids implementation paths, and deleting the timestamp check would break the
one-raw-per-worktree discipline.

Fix: a narrow, auditable exemption. `cross_raw_governance_repair_reason()`
recognises a touched raw issue document whose BASELINE is already terminal
(phase_state dropped/absorbed + platform_state: closed) and whose working copy
keeps it terminal without changing promoted_children. GATE 1b emits a warning
and continues for such paths; every other foreign-key document is still
rejected.

Runs against two roots:
  RED   : GATE_SOURCE_ROOT=<baseline worktree>   (no exemption -> FAIL)
  GREEN : GATE_SOURCE_ROOT=<this worktree>       (exemption -> PASS)
Exit 0 iff zero failures; prints "SUMMARY: N ok, M failed".
"""
from __future__ import annotations

import argparse
import importlib.util
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[4]
SRC = Path(os.environ.get("GATE_SOURCE_ROOT", str(PROJECT))).resolve()

OK = 0
BAD = 0


def ok(label: str) -> None:
    global OK
    OK += 1
    print(f"  [ok] {label}")


def bad(label: str) -> None:
    global BAD
    BAD += 1
    print(f"  [FAIL] {label}")


def expect(cond: bool, label: str) -> None:
    (ok if cond else bad)(label)


def load_gate(src: Path):
    from importlib.machinery import SourceFileLoader

    path = src / "docs/system/workspace/scripts/quality/governance-merge-gate"
    sys.path.insert(0, str(src / "docs/system/workspace/scripts/lifecycle"))
    loader = SourceFileLoader("gate_cross_raw_probe", str(path))
    spec = importlib.util.spec_from_loader("gate_cross_raw_probe", loader)
    module = importlib.util.module_from_spec(spec)
    sys.modules["gate_cross_raw_probe"] = module
    loader.exec_module(module)
    return module


def _run_git(repo: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True)


def _raw_text(phase: str, platform: str, promoted: str = "[]", key: str = "raw-20260101T000000Z") -> str:
    return (
        f"---\nlocal_id: {key}\nkind: raw\n"
        f"phase_state: {phase}\nplatform_state: {platform}\n"
        f"promoted_children: {promoted}\n---\n\n# t\n"
    )


KEYS = {
    "dropped": "docs/B1-docs/raw-20260101T000000Z/issue.md",
    "absorbed": "docs/B1-docs/raw-20260102T000000Z/issue.md",
    "active": "docs/B1-docs/raw-20260103T000000Z/issue.md",
    "revived": "docs/B1-docs/raw-20260104T000000Z/issue.md",
    "open_platform": "docs/B1-docs/raw-20260105T000000Z/issue.md",
    "children": "docs/B1-docs/raw-20260106T000000Z/issue.md",
}

RAW_KEY_BY_NAME = {name: re_key for name, re_key in zip(
    KEYS, [f"raw-2026010{i}T000000Z" for i in range(1, 7)]
)}


def helper_checks(gate) -> None:
    print("=== HELPER: cross-raw governance repair classification ===")
    tmp = Path(tempfile.mkdtemp(prefix="gate-cross-raw."))
    try:
        _run_git(tmp, "init", "-q")
        _run_git(tmp, "config", "user.email", "t@example.test")
        _run_git(tmp, "config", "user.name", "t")

        baselines = {
            "dropped": _raw_text("dropped", "closed", key=RAW_KEY_BY_NAME["dropped"]),
            "absorbed": _raw_text("absorbed", "closed", key=RAW_KEY_BY_NAME["absorbed"]),
            "active": _raw_text("proposed", "open", key=RAW_KEY_BY_NAME["active"]),
            "revived": _raw_text("dropped", "closed", key=RAW_KEY_BY_NAME["revived"]),
            "open_platform": _raw_text("dropped", "open", key=RAW_KEY_BY_NAME["open_platform"]),
            "children": _raw_text("dropped", "closed", key=RAW_KEY_BY_NAME["children"]),
        }
        for name, text in baselines.items():
            path = tmp / KEYS[name]
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        _run_git(tmp, "add", "-A")
        _run_git(tmp, "commit", "-qm", "baseline")

        # Working tree: repairs keep the terminal state; negative cases do not.
        after = {
            "dropped": _raw_text("dropped", "closed", key=RAW_KEY_BY_NAME["dropped"]),
            "absorbed": _raw_text("absorbed", "closed", key=RAW_KEY_BY_NAME["absorbed"]),
            "active": _raw_text("proposed", "open", key=RAW_KEY_BY_NAME["active"]),
            "revived": _raw_text("proposed", "closed", key=RAW_KEY_BY_NAME["revived"]),
            "open_platform": _raw_text("dropped", "open", key=RAW_KEY_BY_NAME["open_platform"]),
            "children": _raw_text("dropped", "closed",
                                  promoted=f"[{RAW_KEY_BY_NAME['children']}-A]",
                                  key=RAW_KEY_BY_NAME["children"]),
        }
        for name, text in after.items():
            (tmp / KEYS[name]).write_text(text, encoding="utf-8")

        old_root = gate.ROOT_DIR
        gate.ROOT_DIR = str(tmp)
        ns = argparse.Namespace(staged=True, range=None)
        try:
            reason_dropped = gate.cross_raw_governance_repair_reason(KEYS["dropped"], ns)
            expect(
                isinstance(reason_dropped, str) and "cross-raw governance repair" in reason_dropped,
                f"AT-401 terminal dropped raw is exempted (got {reason_dropped!r})",
            )
            reason_absorbed = gate.cross_raw_governance_repair_reason(KEYS["absorbed"], ns)
            expect(
                isinstance(reason_absorbed, str) and "cross-raw governance repair" in reason_absorbed,
                f"AT-402 terminal absorbed raw is exempted (got {reason_absorbed!r})",
            )
            negatives = (
                ("active", "AT-403 active raw is NOT exempted"),
                ("revived", "AT-404 revived raw is NOT exempted"),
                ("open_platform", "AT-404 non-closed platform is NOT exempted"),
                ("children", "AT-405 changed promoted_children is NOT exempted"),
            )
            for name, label in negatives:
                got = gate.cross_raw_governance_repair_reason(KEYS[name], ns)
                expect(got is None, f"{label} (got {got!r})")
        finally:
            gate.ROOT_DIR = old_root
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def wiring_checks(src: Path) -> None:
    """AT-406: the helper must be called from GATE 1b, not merely defined."""
    print("=== WIRING: GATE 1b calls the helper ===")
    gate_path = src / "docs/system/workspace/scripts/quality/governance-merge-gate"
    text = gate_path.read_text(encoding="utf-8")
    start = text.find("GATE 1b:")
    expect(start != -1, "AT-406 GATE 1b block marker found")
    block = text[start:start + 6000] if start != -1 else ""
    expect("cross_raw_governance_repair_reason" in block,
           "AT-406 GATE 1b block calls cross_raw_governance_repair_reason")
    expect("warnings.append" in block,
           "AT-406 GATE 1b block records a warning on exemption")


class _NoCapability:
    """Baseline stub: every helper assertion reports RED individually."""

    ROOT_DIR = ""

    @staticmethod
    def cross_raw_governance_repair_reason(rel_path: str, args) -> None:
        return None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--source-dir", default=None)
    args = ap.parse_args()
    src = Path(args.source_dir).resolve() if args.source_dir else SRC
    try:
        gate = load_gate(src)
        if not hasattr(gate, "cross_raw_governance_repair_reason"):
            raise AttributeError("cross_raw_governance_repair_reason (exemption missing)")
    except Exception as exc:
        print(f"  [info] gate module unusable ({type(exc).__name__}); "
              f"running against a no-capability stub")
        gate = _NoCapability()
    helper_checks(gate)
    wiring_checks(src)
    print(f"SUMMARY: {OK} ok, {BAD} failed")
    return 1 if BAD else 0


if __name__ == "__main__":
    raise SystemExit(main())
