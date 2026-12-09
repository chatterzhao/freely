#!/usr/bin/env python3
"""Contract tests for raw-20261208T155929Z: master branch guidance."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
F = ROOT / "docs/system/workspace/scripts/runtime/freely"


class MasterBranchTests(unittest.TestCase):
    def test_AT001_minimal_fix_hint(self):
        text = F.read_text(encoding="utf-8")
        idx = text.index("项目包含不符合 freely 规范的分支名")
        block = text[idx:idx+1400]
        self.assertIn("检测到 git 默认分支 master", block)
        self.assertIn("branch -m master main", block)


if __name__ == "__main__":
    unittest.main(verbosity=2)
