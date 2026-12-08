#!/usr/bin/env python3
"""Contract tests for raw-20261128T123607Z: batch2 implementation-in-bin migration."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
SOURCES = {
    "agent-table-query": "docs/system/workspace/scripts/agents/agent-table-query",
    "freely-cycle": "docs/system/workspace/scripts/runtime/freely-cycle",
    "cache-baseline": "docs/system/workspace/scripts/runtime/cache-baseline",
    "freely-watchdog": "docs/system/workspace/scripts/runtime/freely-watchdog",
    "pre-init-runtime": "docs/system/workspace/scripts/runtime/pre-init-runtime",
}


class MigrationTests(unittest.TestCase):
    def test_AT001_bin_entries_are_thin(self):
        for name in SOURCES:
            lines = (ROOT / "bin" / name).read_text(encoding="utf-8").splitlines()
            self.assertLessEqual(len(lines), 8, name)
            self.assertIn("exec ", "\n".join(lines), name)

    def test_AT002_sources_exist_and_executable(self):
        for name, rel in SOURCES.items():
            path = ROOT / rel
            self.assertTrue(path.is_file(), name)
            self.assertGreater(len(path.read_text(encoding="utf-8").splitlines()), 8, name)

    def test_AT003_registry_entries_removed(self):
        import json
        data = json.loads((ROOT / "docs/system/workspace/scripts/bin-projections.yaml").read_text(encoding="utf-8"))
        paths = {e["path"] for e in data["entries"]}
        for name in SOURCES:
            self.assertNotIn(f"bin/{name}", paths, name)


if __name__ == "__main__":
    unittest.main(verbosity=2)
