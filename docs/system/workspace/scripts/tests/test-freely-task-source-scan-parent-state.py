#!/usr/bin/env python3
"""AT-002 (raw-20261210T124043Z): scan skips in-progress I-* issues whose
parent RAW is absorbed/non-terminal/active, but keeps reporting genuinely
orphaned non-terminal I-* issues.

Run against unfixed scan.py -> FAIL (RED); fixed -> PASS (GREEN).
"""
import importlib.util
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
SCAN = ROOT / "docs" / "system" / "workspace" / "scripts" / "runtime" / "task-lifecycle-scan.py"
LIFECYCLE = SCAN.parent.parent / "lifecycle"
if str(LIFECYCLE) not in sys.path:
    sys.path.insert(0, str(LIFECYCLE))
RUNTIME = str(SCAN.parent)
if RUNTIME not in sys.path:
    sys.path.insert(0, RUNTIME)

spec = importlib.util.spec_from_file_location("tscan_parent_int", str(SCAN))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

# Deterministic platform layer: no platform issues, no network.
mod._detect_platforms = lambda project: ["github"]
mod.get_platform_open_issues = lambda project, label=None: {}
mod.get_all_platform_issue_states = lambda project, issues: {}
mod.get_worktrees = lambda project: []


def write_raw(root: Path, key: str, phase: str) -> None:
    d = root / "docs" / "B1-docs" / f"raw-{key}"
    d.mkdir(parents=True, exist_ok=True)
    (d / "issue.md").write_text(
        f"---\nschema_version: '1'\nlocal_id: raw-{key}\nkind: raw\n"
        f"phase_state: {phase}\nplatform_state: closed\nabsorbed_into: ''\n"
        f"platform_ids: {{}}\npriority: ''\nseverity: P2\n---\n\n# raw {key}\n",
        encoding="utf-8",
    )


def write_linked(root: Path, key: str, phase: str) -> None:
    d = root / "docs" / "B2-docs" / "runtime" / "scan" / f"raw-{key}" / "issues"
    d.mkdir(parents=True, exist_ok=True)
    (d / f"I-{key}-A.md").write_text(
        f"---\nschema_version: '1'\nlocal_id: I-{key}-A\nkind: linked\n"
        f"phase_state: {phase}\nplatform_state: open\npromoted_from: raw-{key}\n"
        f"platform_ids: {{}}\n---\n\n# I-{key}-A\n",
        encoding="utf-8",
    )


def main() -> int:
    absorbed_key = "20261211T990001Z"   # normal in-progress -> must be skipped
    dropped_key = "20261211T990002Z"    # parent ended -> must still be reported
    with tempfile.TemporaryDirectory() as td:
        project = Path(td)
        (project / ".freely" / "run").mkdir(parents=True, exist_ok=True)
        write_raw(project, absorbed_key, "absorbed")
        write_linked(project, absorbed_key, "in_dev")
        write_raw(project, dropped_key, "dropped")
        write_linked(project, dropped_key, "in_dev")
        result = mod.scan(project)

    items = result["items"]
    keys = {it.get("key") for it in items}
    assert f"I-{absorbed_key}-A" not in keys, (
        f"in-progress I-* with absorbed parent must be skipped; got {items}")
    orphan = [it for it in items if it.get("key") == f"I-{dropped_key}-A"]
    assert len(orphan) == 1, f"orphan non-terminal I-* must be reported; got {items}"
    assert orphan[0].get("subcategory") == "2a_non_terminal", orphan[0]
    print("all parent-state scan assertions passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
