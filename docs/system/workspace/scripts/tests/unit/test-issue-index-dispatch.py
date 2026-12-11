#!/usr/bin/env python3
"""Function-level regression test for raw-20261210T122017Z.

`freely issue-index` is documented in AGENTS.md but was never dispatched by
the thin-command layer in bin/freely; bin/issue-index also dropped --project.
These tests pin both wiring contracts at the unit level.
"""
from __future__ import annotations

from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[6]
assert (ROOT / "AGENTS.md").is_file(), f"unexpected repo root: {ROOT}"


class IssueIndexDispatchTest(unittest.TestCase):
    def test_freely_dispatches_issue_index(self):
        src = (ROOT / "bin/freely").read_text(encoding="utf-8", errors="replace")
        self.assertIn('"issue-index"', src, "bin/freely must name the issue-index command")
        self.assertIn("bin/issue-index", src, "bin/freely must route to bin/issue-index")

    def test_issue_index_forwards_project(self):
        src = (ROOT / "bin/issue-index").read_text(encoding="utf-8", errors="replace")
        self.assertIn("--project", src, "bin/issue-index must forward --project")
        self.assertIn('"$ROOT_DIR"', src, "bin/issue-index must bind --project to repo root")


if __name__ == "__main__":
    unittest.main()
