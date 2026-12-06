#!/usr/bin/env python3
"""raw-20261205T074157Z: the platform issue body must be human readable.

Machine metadata must stay recoverable (``pull_raw_issue`` strict branch) while
the *visible* body carries only human content. New format: an invisible
``<!-- freely-raw-meta: {...} -->`` comment replaces the visible YAML
frontmatter; ``workflow_kind`` moves into an HTML comment too. Legacy ``---``
bodies must keep materializing.

Cases:
  visible    — visible projection has no YAML / duplicate header / field table / internal fields
  roundtrip  — new body -> pull_raw_issue -> strict materialization
  legacy     — old ``---`` body -> pull_raw_issue -> strict materialization
  reconcile  — new body reconciles allow; real drift still blocks
"""
from __future__ import annotations

import argparse
import importlib.util
import re
import sys
import tempfile
from pathlib import Path
from unittest import mock

SRC = Path(__file__).resolve().parents[5]
CONTRACT_REL = "docs/system/workspace/scripts/sync/issue_create_contract.py"
ADAPTER_REL = "docs/system/workspace/scripts/sync/platform-adapter.py"
GATE_REL = "docs/system/workspace/scripts/lifecycle/raw-reconciliation-gate.py"
RECON_REL = "docs/system/workspace/scripts/lifecycle/raw_reconciliation.py"

KEY = "20261205T074157Z"
LOCAL_ID = f"raw-{KEY}"
TITLE = "fix: raw issue 正文 Markdown 格式可读性"

OK = 0
BAD = 0


def ok(label: str) -> None:
    global OK
    OK += 1
    print("  [ok] " + label)


def bad(label: str) -> None:
    global BAD
    BAD += 1
    print("  [FAIL] " + label)


def check(cond: bool, label: str) -> None:
    (ok if cond else bad)(label)


def scripts_on_path() -> None:
    for rel in ("lifecycle", "sync"):
        entry = str(SRC / "docs/system/workspace/scripts" / rel)
        if entry not in sys.path:
            sys.path.insert(0, entry)


def load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def contract():
    scripts_on_path()
    return load(SRC / CONTRACT_REL, "contract_readability")


def fixture_metadata() -> dict:
    scripts_on_path()
    from raw_metadata_contract import RAW_METADATA_FIELDS

    defaults = {
        "schema_version": "1", "local_id": LOCAL_ID, "kind": "raw",
        "phase_state": "proposed", "absorbed_into": "", "platform_ids": {},
        "primary_platform": "github", "canonical_issue_path": "",
        "last_synced_comment_at": {}, "hash": "",
        "created_at": "2026-12-05T07:41:57Z", "updated_at": "2026-12-05T07:41:57Z",
        "intake_id": "", "author": "platform", "channel": "gitee",
        "session_refs": [], "platform_state": "open", "promoted_children": [],
        "source_candidate": "", "completed_at": "", "closeout_note": "",
        "severity": "P2",
    }
    return {key: defaults.get(key, "") for key in RAW_METADATA_FIELDS}


def human_body() -> str:
    return "## 背景\n\n这是人类可读的正文，首屏即实质内容。\n\n## 验收\n\n1. 正文可读。\n"


def local_document(human: str) -> str:
    import yaml

    rendered = yaml.safe_dump(
        fixture_metadata(), default_flow_style=False, allow_unicode=True, sort_keys=False
    ).strip()
    return f"---\n{rendered}\n---\n\n# {TITLE}\n\n{human}\n"


def legacy_platform_body(human: str) -> str:
    """Reproduce the OLD visible projection: YAML + duplicate header + table."""
    import yaml

    dumped = yaml.safe_dump(
        fixture_metadata(), default_flow_style=False, allow_unicode=True, sort_keys=False
    ).strip()
    return (
        f"---\n{dumped}\n---\n\n"
        f"workflow_kind: fix\n\n"
        f"## {TITLE}\n\n"
        f"| Field | Value |\n|-------|-------|\n| local_id | `{LOCAL_ID}` |\n\n---\n\n"
        f"> **Freely 治理**：这是 raw issue `{LOCAL_ID}`。\n\n"
        f"{human}"
    )


def replica(body: str, comments=None) -> dict:
    return {
        "status": "ok", "raw_key": LOCAL_ID, "issue_id": "4842",
        "url": "https://example.invalid/issues/4842",
        "title": f"[RAW-{KEY}] {TITLE}", "body": body,
        "created_at": "2026-12-05T07:41:57Z", "updated_at": "2026-12-05T07:41:57Z",
        "labels": ["kind/raw", "phase/proposed", "severity/P2"],
        "comments": list(comments or []),
        "state": "OPEN",
    }


def strip_html_comments(text: str) -> str:
    return re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL)


def pull(body: str) -> Path:
    scripts_on_path()
    adapter = load(SRC / ADAPTER_REL, "adapter_readability")
    target = Path(tempfile.mkdtemp(prefix="readability-pull-")) / f"docs/B1-docs/raw-{KEY}"
    target.mkdir(parents=True, exist_ok=True)
    rep = replica(body)
    with mock.patch.object(adapter, "discover_raw_replicas", return_value={"github": rep}), \
         mock.patch.object(adapter, "check_and_claim_assignee", return_value=(True, "ok")), \
         mock.patch.object(adapter, "severity_from_replicas", return_value=(None, [])):
        adapter.pull_raw_issue(KEY, target)
    return target / "issue.md"


def read_fm(path: Path) -> dict:
    import yaml

    text = path.read_text(encoding="utf-8")
    parts = text.split("---", 2)
    return yaml.safe_load(parts[1]) or {}


def case_visible() -> None:
    print("=== visible ===")
    c = contract()
    out = c.platform_body(LOCAL_ID, TITLE, fixture_metadata(), human_body())
    visible = strip_html_comments(out)
    check("<!-- freely-raw-meta:" in out, "V1 machine metadata carried in an invisible HTML comment")
    check("schema_version" not in visible, "V2 no YAML schema_version in visible body")
    check("| Field | Value |" not in visible, "V3 no duplicate field table")
    check(f"## {TITLE}" not in visible, "V4 no duplicated title heading")
    for internal in ("platform_ids", "synced_at", "session_refs", "promoted_children", "workflow_kind:"):
        check(internal not in visible, f"V5 no leaked internal marker '{internal}'")
    check("## 背景" in visible, "V6 human content present in visible body")


def case_roundtrip() -> None:
    print("=== roundtrip ===")
    c = contract()
    body = c.platform_body(LOCAL_ID, TITLE, fixture_metadata(), human_body())
    path = pull(body)
    fm = read_fm(path)
    check(str(fm.get("schema_version")) == "1", "W1 pull kept strict schema_version")
    check(fm.get("local_id") == LOCAL_ID, "W2 pull kept local_id")
    check(fm.get("kind") == "raw", "W3 pull kept kind")
    check(fm.get("created_at") == "2026-12-05T07:41:57Z", "W4 pull kept created_at")
    scripts_on_path()
    from raw_metadata_contract import validate

    try:
        validate(fm, require_canonical_file=False)
        check(True, "W5 strict metadata validates")
    except Exception as exc:  # noqa: BLE001
        bad(f"W5 strict metadata validates ({exc})")


def case_legacy() -> None:
    print("=== legacy ===")
    path = pull(legacy_platform_body(human_body()))
    fm = read_fm(path)
    check(str(fm.get("schema_version")) == "1", "X1 legacy '---' body still materializes strict")
    check(fm.get("local_id") == LOCAL_ID, "X2 legacy pull kept local_id")
    check(fm.get("kind") == "raw", "X3 legacy pull kept kind")


def verdict(local_text: str, platform_body_text: str) -> dict:
    scripts_on_path()
    gate = load(SRC / GATE_REL, "gate_readability")
    recon = load(SRC / RECON_REL, "recon_readability")
    with tempfile.TemporaryDirectory(prefix="readability-gate-") as td:
        path = Path(td) / "issue.md"
        path.write_text(local_text, encoding="utf-8")
        local = gate._local_record(path, KEY)
    return recon.reconcile(
        raw_key=KEY,
        configured_platforms=["github"],
        replicas={"github": replica(platform_body_text)},
        local=local,
    )


def case_reconcile() -> None:
    print("=== reconcile ===")
    c = contract()
    human = human_body()
    body = c.platform_body(LOCAL_ID, TITLE, fixture_metadata(), human)
    receipt = verdict(local_document(human), body)
    check(receipt["ok"] and receipt["decision"] == "allow",
          "R1 a healthy new-format body reconciles as allow")
    drifted = body.replace("这是人类可读的正文", "平台侧被手工改写")
    receipt2 = verdict(local_document(human), drifted)
    check((not receipt2["ok"]) and receipt2["decision"] == "block",
          "R2 a real body drift still blocks")
    check("content_diverged" in {item["code"] for item in receipt2["diagnostics"]},
          "R3 the drift diagnostic is content_diverged")


CASES = {
    "visible": case_visible,
    "roundtrip": case_roundtrip,
    "legacy": case_legacy,
    "reconcile": case_reconcile,
}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--case", choices=sorted(CASES))
    args = parser.parse_args(argv)
    print("raw-20261205T074157Z source: " + str(SRC))
    selected = [args.case] if args.case else list(CASES)
    for name in selected:
        CASES[name]()
    print(f"SUMMARY: {OK} ok, {BAD} failed")
    return 1 if BAD else 0


if __name__ == "__main__":
    raise SystemExit(main())
