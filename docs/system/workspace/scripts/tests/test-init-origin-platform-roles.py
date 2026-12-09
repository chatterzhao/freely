#!/usr/bin/env python3
"""Init derives platform roles from origin (raw-20261209T065642Z).

FREELY_TRUTH_ROOT may point to a baseline tree for RED evidence.
"""
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
TRUTH = Path(os.environ.get("FREELY_TRUTH_ROOT") or ROOT)


class TestInitOriginRoles(unittest.TestCase):
    def test_origin_role_detection(self):
        with tempfile.TemporaryDirectory() as d:
            subprocess.run(["git", "init", "-q", d], check=True)
            subprocess.run(["git", "-C", d, "remote", "add", "origin",
                            "https://gitee.com/example/demo.git"], check=True)
            common = TRUTH / "docs/system/workspace/scripts/runtime/lib/common.sh"
            out = subprocess.run(
                ["bash", "-c", f'source "{common}" >/dev/null 2>&1; detect_repo_platform_roles "{d}"'],
                capture_output=True, text=True)
            self.assertIn("primary=gitee", out.stdout, out.stderr + out.stdout)

    def test_template_seeding_and_docs(self):
        cfg = (TRUTH / "docs/system/workspace/scripts/runtime/freely_config.py").read_text(encoding="utf-8")
        self.assertIn("config.toml.example", cfg)
        ex = (TRUTH / "templates/config.toml.example").read_text(encoding="utf-8")
        for token in ("PRIMARY", "INTAKE", "CI_REQUIRED", "origin"):
            self.assertIn(token, ex, token)
        freely = (TRUTH / "docs/system/workspace/scripts/runtime/freely").read_text(encoding="utf-8")
        self.assertIn("detect_repo_platform_roles", freely)


if __name__ == "__main__":
    unittest.main()
