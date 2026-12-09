#!/usr/bin/env python3
"""引用完整性回归测试 — raw-20261209T035424Z.

断言 freely-ai-cli-availability-manager SKILL.md 的 references/ 相对链接
全部指向真实文件，且删并前的旧名不再出现。
"""
import os
import re
import sys
import unittest

SKILL = os.path.join(
    os.path.dirname(__file__), "..", "..", "..", "skills",
    "freely-ai-cli-availability-manager", "SKILL.md",
)
SKILL = os.path.normpath(SKILL)
SKILL_DIR = os.path.dirname(SKILL)

LEGACY = [
    "references/provider-setup.md",
    "references/mcp-install.md",
    "references/runtime-policy.md",
    "references/verification-checklist.md",
]
MERGED = [
    "references/merged-provider-setup.md",
    "references/merged-mcp-install.md",
    "references/merged-runtime-policy.md",
    "references/merged-verification-checklist.md",
]


def _body():
    with open(SKILL, encoding="utf-8") as f:
        return f.read()


class TestSkillReferenceIntegrity(unittest.TestCase):
    def test_no_legacy_names(self):
        body = _body()
        for name in LEGACY:
            self.assertNotIn(name, body, f"旧名未清除: {name}")

    def test_merged_names_referenced(self):
        body = _body()
        for name in MERGED:
            self.assertIn(name, body, f"merged 引用缺失: {name}")

    def test_all_relative_links_exist(self):
        body = _body()
        links = re.findall(r"\]\((references/[^)]+)\)", body)
        self.assertTrue(links, "未解析到任何 references 相对链接")
        for link in links:
            path = os.path.join(SKILL_DIR, link)
            self.assertTrue(os.path.isfile(path), f"断链: {link}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
