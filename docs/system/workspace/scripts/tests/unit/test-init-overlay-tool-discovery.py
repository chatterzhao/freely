#!/usr/bin/env python3
"""init overlay 工具发现回归测试 — raw-20261209T080840Z.

断言 freely 的 _init_acp_tool_setup 用 tool-registry-query.py --list
（经 _resolve_registry 合并 overlay），而不是不存在的 _list_tools 子命令。
"""
import os
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "..", "..", ".."))
FREELY = os.path.join(ROOT, "docs", "system", "workspace", "scripts", "runtime", "freely")
QUERY = os.path.join(ROOT, "docs", "system", "workspace", "scripts", "runtime", "tool-registry-query.py")
REGISTRY = os.path.join(ROOT, "docs", "system", "workspace", "tools", "tool-registry.toml")


def _init_body():
    with open(FREELY, encoding="utf-8") as f:
        s = f.read()
    m = re.search(r"_init_acp_tool_setup\(\)\s*\{(.*?)\n  \}", s, re.S)
    return m.group(1) if m else ""


class TestInitOverlayDiscovery(unittest.TestCase):
    def test_01_init_uses_list_flag(self):
        body = _init_body()
        self.assertIn("--list", body, "init 未使用 --list 列举工具")

    def test_02_no_legacy_list_tools_call(self):
        body = _init_body()
        self.assertNotIn("_list_tools", body, "init 仍用不存在的 _list_tools 子命令")

    def test_03_existing_four_tools_discovered(self):
        out = subprocess.run(
            [sys.executable, QUERY, REGISTRY, "--list"],
            capture_output=True, text=True,
        )
        tools = set(out.stdout.split())
        for t in ("claude", "cline", "codex", "opencode"):
            self.assertIn(t, tools, f"既有工具缺失: {t}")

    def test_04_overlay_tool_discovered(self):
        # _resolve_registry merges <root>/.freely/acp-tool-config.toml.
        # Use a temp project root overlay and confirm --list includes it.
        with tempfile.TemporaryDirectory() as td:
            proj = os.path.join(td, "proj")
            os.makedirs(os.path.join(proj, ".freely"))
            with open(os.path.join(proj, ".freely", "acp-tool-config.toml"), "w", encoding="utf-8") as f:
                f.write('[qoder]\nacp.binary = "qoder-acp"\n')
            # Registry copy inside temp project root so _find_project_root finds overlay.
            reg = os.path.join(proj, "tool-registry.toml")
            with open(REGISTRY, encoding="utf-8") as src, open(reg, "w", encoding="utf-8") as dst:
                dst.write(src.read())
            env = dict(os.environ)
            env["FREELY_PROJECT"] = proj
            out = subprocess.run(
                [sys.executable, QUERY, reg, "--list"],
                capture_output=True, text=True, env=env,
            )
            self.assertIn("qoder", out.stdout.split(), "overlay 自定义工具未被 --list 发现")


if __name__ == "__main__":
    unittest.main(verbosity=2)
