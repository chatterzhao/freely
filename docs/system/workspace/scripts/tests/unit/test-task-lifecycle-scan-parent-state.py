#!/usr/bin/env python3
"""AT-001 (raw-20261210T124043Z): linked_parent_raw_key resolves the parent
RAW key from promoted_from / source_raw / I-{raw_key}-{suffix} name.

Run against unfixed task-lifecycle-scan.py -> AttributeError (RED).
"""
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
SCAN = ROOT / "docs" / "system" / "workspace" / "scripts" / "runtime" / "task-lifecycle-scan.py"
LIFECYCLE = SCAN.parent.parent / "lifecycle"
if str(LIFECYCLE) not in sys.path:
    sys.path.insert(0, str(LIFECYCLE))
RUNTIME = str(SCAN.parent)
if RUNTIME not in sys.path:
    sys.path.insert(0, RUNTIME)

spec = importlib.util.spec_from_file_location("tscan_parent_unit", str(SCAN))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

resolve = mod.linked_parent_raw_key


def main() -> int:
    # The helper returns the bare key used to index `issues_by_raw`.
    cases = [
        ({"name": "I-20261211T010203Z-A", "promoted_from": "raw-20261211T010203Z",
          "source_raw": ""}, "20261211T010203Z"),
        ({"name": "I-20261211T010203Z-A", "promoted_from": "",
          "source_raw": "raw-20261211T010203Z"}, "20261211T010203Z"),
        ({"name": "I-20261211T010203Z-A", "promoted_from": "", "source_raw": ""},
         "20261211T010203Z"),
        ({"name": "I-unrelated", "promoted_from": "", "source_raw": ""}, ""),
    ]
    for iss, expected in cases:
        actual = resolve(iss)
        assert actual == expected, (iss, actual, expected)
    print("all parent-resolution assertions passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
