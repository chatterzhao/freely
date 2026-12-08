#!/usr/bin/env python3
"""Contract tests for raw-20261208T163522Z: credential discovery."""
import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
MOD = ROOT / "docs/system/workspace/scripts/sync/platform_credentials.py"
spec = importlib.util.spec_from_file_location("platform_credentials_under_test", MOD)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


class CredentialDiscoveryTests(unittest.TestCase):
    def test_AT001_discovers_configured_platforms(self):
        out = m.discover_all(["gitee", "github"])
        self.assertEqual([r["platform"] for r in out["platforms"]], ["gitee", "github"])
        for r in out["platforms"]:
            self.assertIn("source", r)
            self.assertNotIn("token", r)

    def test_AT002_unknown_platform_gets_hint(self):
        out = m.discover("unknown-platform")
        self.assertFalse(out["ready"])
        self.assertIn("hint", out)

    def test_AT003_config_template_documents_platforms(self):
        text = (ROOT / "templates/config.toml.example").read_text(encoding="utf-8")
        self.assertIn("gitee,github", text)
        self.assertIn("最多两个", text)


if __name__ == "__main__":
    unittest.main(verbosity=2)
