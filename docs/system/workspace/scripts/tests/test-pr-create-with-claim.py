#!/usr/bin/env python3
"""PR claim coordination regression (raw-20261208T073734Z / I-20261208T073734Z-A).

Covers three independent contracts, all offline (no platform network):
  AT-001 Gitee `create_pr` transparently passes `labels` (atomic doing claim).
  AT-002 GitHub path: create -> add_label(doing) -> confirm, record order.
  AT-003 `pr_create_with_claim` returns acquired / claimed / degraded tristate.
"""
import importlib.util
import os
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
PA = ROOT / "docs/system/workspace/scripts/sync/platform-adapter.py"
spec = importlib.util.spec_from_file_location("pa", PA)
pa = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pa)

KEY = "20261208T073734Z"


class GiteeLabelsTests(unittest.TestCase):
    def test_gitee_create_pr_transparent_labels(self):
        captured = {}
        orig_api = pa.GiteeHandler._api

        def fake_api(self, method, path, payload=None):
            captured.update(payload or {})
            return 200, {"number": "1", "html_url": "https://e/1"}

        pa.GiteeHandler._api = fake_api
        try:
            h = pa.GiteeHandler()
            r = h.create_pr("feat/x", "develop", "t", "b", labels="doing")
            self.assertEqual(r["status"], "created")
            self.assertEqual(captured.get("labels"), "doing",
                             "Gitee create_pr must pass labels through to POST /pulls")
        finally:
            pa.GiteeHandler._api = orig_api


class PrCreateWithClaimTests(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory(prefix="freely-pr-claim-")
        self.root = Path(self.td.name)
        (self.root / ".freely").mkdir(parents=True)
        self.old_root = os.environ.get("FREELY_PROJECT_ROOT")
        os.environ["FREELY_PROJECT_ROOT"] = str(self.root)
        self.orig_handler = pa._handler_for
        self.orig_platforms = pa.configured_platforms

    def tearDown(self):
        pa._handler_for = self.orig_handler
        pa.configured_platforms = self.orig_platforms
        if self.old_root is None:
            os.environ.pop("FREELY_PROJECT_ROOT", None)
        else:
            os.environ["FREELY_PROJECT_ROOT"] = self.old_root
        self.td.cleanup()

    def _stub(self, name, labels_after, create_status="created"):
        class H:
            pass
        h = H()
        h.name = name
        h.calls = []
        h.labels_after = labels_after
        h.create_status = create_status

        def create_pr(branch, base, title, body, labels=""):
            h.calls.append(("create", labels))
            return {"status": h.create_status, "number": "9", "url": "u"}

        def add_label(number, label):
            h.calls.append(("add", number, label))
            return {"status": "labelled"}

        def pr_labels(number):
            return None if h.labels_after is None else list(h.labels_after)

        h.create_pr = create_pr
        h.add_label = add_label
        h.pr_labels = pr_labels
        return h

    def _claim(self, platforms=("github",), name="github", labels_after=None):
        h = self._stub(name, labels_after)
        pa._handler_for = lambda p: h
        pa.configured_platforms = lambda: list(platforms)
        return h, pa.pr_create_with_claim(KEY, "feat/x", "develop", "t", "b")

    def test_acquired(self):
        self.assertTrue(hasattr(pa, "pr_create_with_claim"), "pr_create_with_claim missing")
        h, r = self._claim(labels_after=["doing"])
        self.assertEqual(r["decision"], "acquired")

    def test_claimed(self):
        h, r = self._claim(labels_after=["kind/raw"])  # my PR lacks doing
        self.assertEqual(r["decision"], "claimed")

    def test_degraded(self):
        h, r = self._claim(labels_after=None)  # confirm read failed
        self.assertEqual(r["decision"], "degraded")

    def test_github_two_step_order(self):
        # GitHub has no create-time label: create followed by add_label(doing).
        h, r = self._claim(labels_after=["doing"], name="github")
        self.assertEqual(r["decision"], "acquired")
        self.assertTrue(any(c[0] == "create" and c[1] == "" for c in h.calls),
                        "GitHub create must not pass labels (no create-time label)")
        self.assertTrue(any(c[0] == "add" for c in h.calls),
                        "GitHub path must add_label after create")


if __name__ == "__main__":
    unittest.main(verbosity=2)