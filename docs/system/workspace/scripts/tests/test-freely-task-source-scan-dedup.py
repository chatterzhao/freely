#!/usr/bin/env python3
"""AT-002 (raw-20261210T105100Z): task-lifecycle-scan dedups platform-open
items and routes 1c_platform_only to B1_proposed.

Integration-level: calls scan() over a temp project with a controlled set of
platform-open issues and asserts the derived view is not double-reported.
Run against unfixed scan.py -> fails (RED); against fixed scan.py -> passes
(GREEN).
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

spec = importlib.util.spec_from_file_location("tscan_dedup", str(SCAN))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

DEMO_KEY = "20261210T990001Z"
FAKE_PLATFORM = {
    "99001": {
        "title": f"[RAW-{DEMO_KEY}] dedup demo",
        "url": f"https://github.com/example/freely/issues/99001",
        "state": "open",
    },
}

# Deterministic platform layer: one OPEN issue with no local raw dir/worktree.
mod._detect_platforms = lambda project: ["github"]
mod.get_platform_open_issues = lambda project, label=None: dict(FAKE_PLATFORM)
mod.get_all_platform_issue_states = lambda project, issues: {}


def main() -> int:
    with tempfile.TemporaryDirectory() as td:
        project = Path(td)
        (project / ".freely" / "run").mkdir(parents=True, exist_ok=True)
        (project / "docs" / "B1-docs").mkdir(parents=True, exist_ok=True)
        result = mod.scan(project)

    items = result["items"]
    matches = [i for i in items if i.get("key") == DEMO_KEY]
    assert len(matches) == 1, (
        f"expected exactly 1 item for {DEMO_KEY}, got {len(matches)}: {matches}"
    )
    assert matches[0].get("station") == "B1_proposed", (
        f"expected station=B1_proposed, got {matches[0].get('station')}"
    )
    keys = [i.get("key") for i in items]
    dups = sorted({k for k in keys if keys.count(k) > 1})
    assert not dups, f"duplicate keys in scan items: {dups}"
    assert result["summary"]["total"] == len(keys), (
        f"summary.total={result['summary']['total']} != unique items={len(keys)}"
    )
    print(
        "[PASS] AT-002 scan dedup + station routing "
        f"(total={result['summary']['total']}, single={DEMO_KEY}, station=B1_proposed)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
