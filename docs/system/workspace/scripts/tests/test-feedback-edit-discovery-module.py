#!/usr/bin/env python3
"""Contract tests for the new feedback edit discovery module and its wiring."""
import argparse
import importlib.util
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
MODULE_PATH = ROOT / "docs/system/workspace/scripts/sync/feedback_edit_discovery.py"
RUNTIME_PATH = ROOT / "docs/system/workspace/scripts/runtime/freely"


def load_module():
    spec = importlib.util.spec_from_file_location("feedback_edit_discovery", MODULE_PATH)
    if spec is None or spec.loader is None:
        raise AssertionError(f"cannot load module: {MODULE_PATH}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def case_module() -> None:
    module = load_module()
    valid = {
        "github": {"issue_number": "4864", "title": "t"},
        "gitee": {"issue_number": "IL0S92", "title": "t"},
    }
    ids = module.build_platform_ids(valid)
    assert ids == {"github": {"issue_id": "4864"}, "gitee": {"issue_id": "IL0S92"}}, ids
    text = module.render_feedback_edit_issue("raw-20261206T081327Z", ids)
    assert "schema_version: '1'" in text and "platform_ids:" in text
    assert "\r\n" not in text, "frontmatter must use LF; Windows CRLF breaks shell split"

    with tempfile.TemporaryDirectory() as tmp:
        issue = Path(tmp) / "issue.md"
        issue.write_bytes(text.replace("\n", "\r\n").encode("utf-8"))
        parsed = module.read_feedback_edit_issue(str(issue))
        assert parsed["kind"] == "raw" and parsed["platform_ids"] == ids, parsed

    errors = module.platform_discovery_errors(
        {"github": {"issue_number": "4864"}, "gitee": {"title": "t"}}
    )
    assert errors and "gitee" in errors[0], errors
    print("OK: module-contract")


def case_static() -> None:
    text = RUNTIME_PATH.read_text(encoding="utf-8")
    start = text.index("cmd_feedback()")
    block_start = text.index('if [[ ! -f "$_issue_file" ]]; then', start)
    block_end = text.index("# Extract platform_ids and kind", block_start)
    block = text[block_start:block_end]
    assert "python3 -c" not in block, "feedback edit discovery must not inline python -c"
    assert "feedback_edit_discovery.py" in block, "feedback edit discovery must call the shared module"
    assert '"$_py"' in block, "feedback edit must resolve python3/python portably"
    assert "TMPDIR" in block, "temp issue path must respect platform temp dir"
    print("OK: runtime-wiring")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--case", choices=["module", "static", "all"], default="all")
    args = parser.parse_args()
    if args.case in ("module", "all"):
        case_module()
    if args.case in ("static", "all"):
        case_static()
    return 0


if __name__ == "__main__":
    sys.exit(main())
