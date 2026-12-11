#!/usr/bin/env python3
"""AT-001/AT-002: cmd_init must call sync_project_tooling_from_source, and the
function must be extracted out of the monolith (raw-20261210T082550Z).

Bug: cmd_init finalizes with `log_info "init complete"` but never calls
sync_project_tooling_from_source, so a fresh project is left without
bin/scripts/agents and doctor always fail-closes.

RED on unfixed baseline:
  - no `sync_project_tooling_from_source "$SELF_ROOT" "$project"` call
  - the function is still defined inline in the monolith (not extracted)
"""
from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
MONOLITH = ROOT / "docs/system/workspace/scripts/runtime/freely"
LIB = ROOT / "docs/system/workspace/scripts/runtime/lib/tooling-sync.sh"

INIT_CALL_RE = re.compile(r'sync_project_tooling_from_source\s+"\$SELF_ROOT"\s+"\$project"')


class InitToolingSyncTests(unittest.TestCase):
    def test_cmd_init_calls_sync_with_self_root(self):
        src = MONOLITH.read_text(encoding="utf-8")
        self.assertRegex(
            src, INIT_CALL_RE,
            "cmd_init wiring must call sync_project_tooling_from_source with "
            "$SELF_ROOT as the source project")

    def test_sync_extracted_to_lib(self):
        src = MONOLITH.read_text(encoding="utf-8")
        self.assertNotIn(
            "sync_project_tooling_from_source() {", src,
            "sync_project_tooling_from_source must be extracted out of the monolith")
        self.assertTrue(LIB.exists(), f"extracted lib missing: {LIB}")
        self.assertIn(
            "sync_project_tooling_from_source() {",
            LIB.read_text(encoding="utf-8"),
            "extracted lib must define sync_project_tooling_from_source")

    def test_lib_is_sourced_by_monolith(self):
        src = MONOLITH.read_text(encoding="utf-8")
        self.assertIn(
            "tooling-sync.sh", src,
            "monolith must source the extracted tooling-sync lib")


if __name__ == "__main__":
    unittest.main(verbosity=2)