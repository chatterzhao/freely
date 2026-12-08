#!/usr/bin/env python3
"""Regression: feedback edit preserves platform machine metadata when no local doc."""
import importlib.util
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
MOD = ROOT / "docs/system/workspace/scripts/sync/feedback_edit_discovery.py"
spec = importlib.util.spec_from_file_location("feedback_edit_discovery", MOD)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

PLATFORM_BODY = (
    '<!-- freely-raw-meta: {"schema_version": "1", "kind": "raw", "severity": "P1", '
    '"phase_state": "proposed", "created_at": "2026-12-07T00:00:00Z", '
    '"primary_platform": "gitee", "author": "platform", "channel": "github"} -->\n'
    '<!-- workflow_kind: fix -->\n\n'
    '## 现象\n原正文\n'
)


class MetadataFidelityTests(unittest.TestCase):
    def test_parse_platform_metadata(self):
        md, wk = mod.metadata_from_platform_body(PLATFORM_BODY)
        self.assertEqual(md.get("severity"), "P1")
        self.assertEqual(md.get("phase_state"), "proposed")
        self.assertEqual(md.get("created_at"), "2026-12-07T00:00:00Z")
        self.assertEqual(wk, "fix")

    def test_render_keeps_full_metadata_and_real_workflow_kind(self):
        text = mod.render_feedback_edit_issue(
            "raw-20261207T125145Z",
            {"gitee": {"issue_id": "IL14GQ"}},
            metadata={"severity": "P1", "phase_state": "proposed", "created_at": "2026-12-07T00:00:00Z"},
            workflow_kind="fix",
        )
        self.assertIn("severity: P1", text)
        self.assertIn("phase_state: proposed", text)
        self.assertIn("workflow_kind: fix", text)
        # The runtime regex must extract 'fix', never degrade to 'unknown'.
        parts = text.split("---\n", 2)
        m = re.search(r"^workflow_kind:\s*(fix|feature)\s*$", parts[2], re.MULTILINE)
        self.assertIsNotNone(m, "runtime regex must match the workflow kind")
        self.assertEqual(m.group(1), "fix")

    def test_edit_platform_body_uses_html_comments(self):
        import tempfile
        text = mod.render_feedback_edit_issue(
            "raw-20261207T125145Z",
            {"gitee": {"issue_id": "IL14GQ"}},
            metadata={"severity": "P1", "phase_state": "proposed", "kind": "raw"},
            workflow_kind="fix",
        )
        with tempfile.TemporaryDirectory() as tmp:
            f = Path(tmp) / "issue.md"
            f.write_text(text, encoding="utf-8")
            body = mod.build_edit_platform_body(
                str(f), "raw-20261207T125145Z", "[RAW-20261207T125145Z] fix: t", "## 现象\n新正文"
            )
        self.assertIn("<!-- freely-raw-meta:", body)
        self.assertIn('"severity": "P1"', body)
        self.assertIn("<!-- workflow_kind: fix -->", body)
        self.assertNotIn("---\n", body.split("-->")[0] if False else body[:5], "no YAML fence at start")
        self.assertIn("新正文", body)
        self.assertIn("Freely 治理", body)

    def test_render_defaults_to_raw_when_no_metadata(self):
        text = mod.render_feedback_edit_issue("raw-K", {"gitee": {"issue_id": "IL1"}})
        self.assertIn("workflow_kind: raw", text)


class RuntimeWiringTests(unittest.TestCase):
    def test_edit_uses_shared_contract_not_inline_yaml(self):
        runtime = (ROOT / "docs/system/workspace/scripts/runtime/freely").read_text(encoding="utf-8")
        start = runtime.index("_platform_body=$(")
        end = runtime.index("# Keep raw platform titles conformant", start)
        block = runtime[start:end]
        self.assertIn("--build-platform-body", block)
        self.assertNotIn("---\\n{parts[1]}---\\n", block,
                         "edit must not write YAML frontmatter straight to platform")

    def test_discovery_fetches_real_body(self):
        module = (ROOT / "docs/system/workspace/scripts/sync/feedback_edit_discovery.py").read_text(encoding="utf-8")
        self.assertIn("fetch_platform_bodies", module)
        self.assertIn("parse_machine_metadata", module)
        self.assertIn("--build-platform-body", module)


if __name__ == "__main__": unittest.main()
