#!/usr/bin/env python3
"""Contract tests for raw-20261208T155032Z: self-host hook sync."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
F = ROOT / "docs/system/workspace/scripts/runtime/freely"


class SelfHostHookSyncTests(unittest.TestCase):
    def test_AT001_identity_short_circuit(self):
        text = F.read_text(encoding="utf-8")
        idx = text.index("sync_repo_hook_assets_from_source()")
        block = text[idx:idx+1200]
        self.assertIn('[[ "$_src_root" == "$_dst_root" ]] && return 0', block)

    def test_AT002_staged_copy(self):
        text = F.read_text(encoding="utf-8")
        idx = text.index("sync_repo_hook_assets_from_source()")
        block = text[idx:idx+1400]
        self.assertIn('_tmp_hooks', block)
        self.assertIn('cp -R "$source_hooks" "$_tmp_hooks"', block)
        self.assertIn('mv "$_tmp_hooks" "$target_hooks"', block)


if __name__ == "__main__":
    unittest.main(verbosity=2)
