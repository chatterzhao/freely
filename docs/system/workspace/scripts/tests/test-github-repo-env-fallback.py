#!/usr/bin/env python3
"""Regression: GitHubHandler._repo honours explicit GH_REPO before network detection."""
import importlib.util
import os
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
PA = ROOT / "docs/system/workspace/scripts/sync/platform-adapter.py"
spec = importlib.util.spec_from_file_location("pa", PA)
pa = importlib.util.module_from_spec(spec); spec.loader.exec_module(pa)

class RepoEnvTests(unittest.TestCase):
    def test_explicit_gh_repo_wins_when_detection_fails(self):
        old = os.environ.get("GH_REPO")
        os.environ["GH_REPO"] = "chatterzhao/freely"
        try:
            h = pa.GitHubHandler()
            h.detect_repo = lambda: ""   # simulate `gh repo view` failure
            self.assertEqual(h._repo(), "chatterzhao/freely")
        finally:
            if old is None: os.environ.pop("GH_REPO", None)
            else: os.environ["GH_REPO"] = old

    def test_detection_still_used_without_gh_repo(self):
        old = os.environ.get("GH_REPO")
        os.environ.pop("GH_REPO", None)
        try:
            h = pa.GitHubHandler()
            h.detect_repo = lambda: "detected/repo"
            self.assertEqual(h._repo(), "detected/repo")
        finally:
            if old is not None: os.environ["GH_REPO"] = old

if __name__ == "__main__": unittest.main()
