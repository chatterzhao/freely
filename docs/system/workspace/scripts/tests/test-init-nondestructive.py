#!/usr/bin/env python3
"""Contract tests for raw-20261210T083332Z: non-destructive init."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
F = ROOT / "docs/system/workspace/scripts/runtime/freely"


def block_after(text: str, marker: str, length: int = 1800) -> str:
    return text[text.index(marker):text.index(marker) + length]


class InitNonDestructiveTests(unittest.TestCase):
    def test_AT001_ai_auth_existing_dir_preserved(self):
        text = F.read_text(encoding="utf-8")
        block = block_after(text, "local _ai_auth_src=", 1200)
        self.assertIn('[[ -d "$_ai_auth_dst" ]]', block,
                      "ai-auth dir guard missing: init still resets existing dir")
        self.assertNotIn('rm -rf "$_ai_auth_dst"', block,
                         "ai-auth dir still unconditionally removed")

    def test_AT002_hooks_path_preserved_with_guidance(self):
        text = F.read_text(encoding="utf-8")
        block = block_after(text, "ensure_repo_hooks_enabled_or_fail()", 900)
        self.assertIn("config --get core.hooksPath", block,
                      "hooksPath guard missing: existing value is overwritten silently")
        self.assertIn("log_warn", block, "no warning when preserving custom hooksPath")
        self.assertIn("return 1", block, "non-git path has no guided failure")
        self.assertNotIn("exit 1", block, "non-git path still uses bare exit 1")

    def test_AT003_only_hook_scripts_get_executable_bit(self):
        text = F.read_text(encoding="utf-8")
        block = block_after(text, "sync_repo_hook_assets_from_source()", 1700)
        self.assertIn("-maxdepth 1", block, "chmod still walks nested non-hook files")
        self.assertIn("! -name", block, "chmod still includes non-hook files")
        self.assertNotIn('find "$target_hooks" -type f | sort', block,
                         "full find -type f chmod loop still present")

    def test_AT004_force_gitignore_backed_up_and_appended(self):
        text = F.read_text(encoding="utf-8")
        block = block_after(text, "local gitignore=", 2200)
        self.assertIn(".gitignore.freely.bak", block,
                      "--force overwrites .gitignore without backup")
        self.assertNotIn('[[ ! -f "$gitignore" || "$force" == "true" ]]', block,
                         "--force still takes the full-overwrite branch")


if __name__ == "__main__":
    unittest.main(verbosity=2)
