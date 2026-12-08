#!/usr/bin/env python3
"""raw-20261204T124211Z: the replica gate must compare like for like.

Two independent defects made a healthy raw report `content_diverged` forever:

1. `raw-reconciliation-gate._local_record()` observed the LOCAL markdown
   verbatim while every push writes `issue_create_contract.platform_body()`,
   which truncates the human body at `BODY_MAX_LINES`. A raw whose human body
   exceeds the cap could therefore never reconcile, and `pr-create-guarded`
   could never pass.
2. Platform issue bodies are pure CRLF, and `platform-adapter.pull_raw_issue()`
   wrote them back through `Path.write_text()`, which translates `\n` to
   `\r\n` on Windows. `\r\n` became `\r\r\n`, and the next read/write round
   trip turned that into a real extra blank line per line — doubling the local
   line count so the cap bit real content instead of whitespace.

The behavioural checks load the REAL modules and stub only transport.
"""
from __future__ import annotations

import importlib.util
import re
import sys
import tempfile
from pathlib import Path
from unittest import mock

SRC = Path(__file__).resolve().parents[5]
ADAPTER_REL = "docs/system/workspace/scripts/sync/platform-adapter.py"
GATE_REL = "docs/system/workspace/scripts/lifecycle/raw-reconciliation-gate.py"
RECON_REL = "docs/system/workspace/scripts/lifecycle/raw_reconciliation.py"
CONTRACT_REL = "docs/system/workspace/scripts/sync/issue_create_contract.py"

KEY = "20261204T124211Z"
LOCAL_ID = f"raw-{KEY}"
TITLE = "fix: long body replica"
COMMENT = "拆解为以下任务:\n1. [I-20261204T124211Z-A](will-be-updated)"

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


def load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def scripts_on_path() -> None:
    for rel in ("lifecycle", "sync"):
        entry = str(SRC / "docs/system/workspace/scripts" / rel)
        if entry not in sys.path:
            sys.path.insert(0, entry)


def contract():
    scripts_on_path()
    return load(SRC / CONTRACT_REL, "contract_body_cap")


def fixture_metadata() -> dict:
    scripts_on_path()
    from raw_metadata_contract import RAW_METADATA_FIELDS

    defaults = {
        "schema_version": "1", "local_id": LOCAL_ID, "kind": "raw",
        "phase_state": "proposed", "absorbed_into": "", "platform_ids": {},
        "primary_platform": "github", "canonical_issue_path": "",
        "last_synced_comment_at": {}, "hash": "",
        "created_at": "2026-12-04T12:42:12Z", "updated_at": "2026-12-04T12:42:12Z",
        "intake_id": "", "author": "platform", "channel": "github",
        "session_refs": [], "platform_state": "open", "promoted_children": [],
        "source_candidate": "", "completed_at": "", "closeout_note": "",
        "severity": "P1",
    }
    return {key: defaults.get(key, "") for key in RAW_METADATA_FIELDS}


def long_human_body() -> str:
    """A human body comfortably longer than BODY_MAX_LINES."""
    lines = ["## 背景", "", "长正文回归夹具。", ""]
    for index in range(1, 61):
        lines += [f"{index}. 第 {index} 条正文内容，用于把人类正文推到上限之上。", ""]
    lines += ["## 验收", "", "1. 截断一致时不得报 content_diverged。", ""]
    return "\n".join(lines)


def local_document(markdown_body: str) -> str:
    import yaml

    rendered = yaml.safe_dump(
        fixture_metadata(), default_flow_style=False, allow_unicode=True, sort_keys=False
    ).strip()
    return f"---\n{rendered}\n---\n\n# {TITLE}\n\n{markdown_body}\n"


def human_lines(text: str, title: str) -> list[str]:
    module = contract()
    # The platform projection now carries its machine metadata in an invisible
    # HTML comment (raw-20261205T074157Z); it is not human body, so drop it
    # before counting lines.
    text = re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL)
    text = text.replace("\r\n", "\n")
    _metadata, body = module.strip_frontmatter(text)
    _kind, body = module.split_workflow_kind(body)
    body = module.strip_local_h1(body)
    body = module.strip_repeated_header(body, title)
    lines = module.drop_comment_channel(body)
    while lines and not lines[0].strip():
        lines.pop(0)
    while lines and not lines[-1].strip():
        lines.pop()
    return lines


def platform_body(markdown_body: str, max_lines: int | None = None) -> str:
    module = contract()
    limit = module.BODY_MAX_LINES if max_lines is None else max_lines
    return module.platform_body(LOCAL_ID, TITLE, fixture_metadata(), markdown_body, limit)


def replica(body: str, comments: list[str] | None = None) -> dict:
    return {
        "status": "ok", "raw_key": LOCAL_ID, "issue_id": "4834",
        "url": "https://example.invalid/issues/4834",
        "title": f"[RAW-{KEY}] {TITLE}", "body": body,
        "created_at": "2026-12-04T12:42:12Z", "updated_at": "2026-12-04T12:42:12Z",
        "labels": ["kind/raw", "phase/proposed", "severity/P1"],
        "comments": list(comments or []),
        "state": "OPEN",
    }


def gate_and_recon():
    scripts_on_path()
    gate = load(SRC / GATE_REL, "gate_body_cap")
    recon = load(SRC / RECON_REL, "recon_body_cap")
    return gate, recon


def verdict(local_text: str, platform: dict) -> dict:
    gate, recon = gate_and_recon()
    with tempfile.TemporaryDirectory(prefix="body-cap-") as td:
        path = Path(td) / "issue.md"
        path.write_text(local_text, encoding="utf-8")
        local = gate._local_record(path, KEY)
    return recon.reconcile(
        raw_key=KEY,
        configured_platforms=["github"],
        replicas={"github": platform},
        local=local,
    )


def materialize(body: str, comments: list[str] | None = None):
    scripts_on_path()
    adapter = load(SRC / ADAPTER_REL, "adapter_body_cap")
    target = Path(tempfile.mkdtemp(prefix="body-cap-pull-")) / f"docs/B1-docs/raw-{KEY}"
    target.mkdir(parents=True, exist_ok=True)
    platform = replica(body, comments)
    with mock.patch.object(adapter, "discover_raw_replicas", return_value={"github": platform}), \
         mock.patch.object(adapter, "check_and_claim_assignee", return_value=(True, "ok")), \
         mock.patch.object(adapter, "severity_from_replicas", return_value=(None, [])):
        adapter.pull_raw_issue(KEY, target)
    return target / "issue.md"


def at_101_long_body_reconciles() -> None:
    print("=== AT-101: a long human body must not be reported as drift ===")
    module = contract()
    human = long_human_body()
    check(len(human_lines(local_document(human), TITLE)) > module.BODY_MAX_LINES,
          "A1 fixture human body really exceeds BODY_MAX_LINES")
    receipt = verdict(local_document(human), replica(platform_body(human)))
    check(receipt["ok"] and receipt["decision"] == "allow",
          "A2 local projection and capped platform copy reconcile")
    check(not receipt["diagnostics"],
          "A3 no diagnostic remains for a healthy long raw")


def at_102_real_drift_still_blocks() -> None:
    print("=== AT-102: real drift must still block ===")
    human = long_human_body()
    drifted = replica(platform_body(human).replace("第 1 条正文内容", "被平台侧手工改写"))
    receipt = verdict(local_document(human), drifted)
    check(not receipt["ok"] and receipt["decision"] == "block",
          "B1 a platform body that differs from the projection blocks")
    check("content_diverged" in {item["code"] for item in receipt["diagnostics"]},
          "B2 the diagnostic is content_diverged")


def at_103_comments_survive_the_projection() -> None:
    print("=== AT-103: the comment dimension must not collapse ===")
    human = long_human_body()
    with_comment = human + f"\n### comment-20261204T130000Z\n- event: promoted\n\n{COMMENT}\n"
    platform = replica(platform_body(with_comment), comments=[COMMENT])
    receipt = verdict(local_document(with_comment), platform)
    check(receipt["ok"] and receipt["decision"] == "allow",
          "C1 an inline comment block still reconciles")
    local_comments = receipt["observations"]["local"]["comments"]
    check(bool(local_comments),
          "C2 the local comment dimension is not empty after projection")


def at_104_missing_h1_still_diagnosed() -> None:
    print("=== AT-104: a document without an H1 keeps its actionable diagnostic ===")
    human = long_human_body()
    text = local_document(human).replace(f"# {TITLE}\n\n", "", 1)
    gate, recon = gate_and_recon()
    with tempfile.TemporaryDirectory(prefix="body-cap-noh1-") as td:
        path = Path(td) / "issue.md"
        path.write_text(text, encoding="utf-8")
        local = gate._local_record(path, KEY)
    receipt = recon.reconcile(
        raw_key=KEY, configured_platforms=["github"],
        replicas={"github": replica(platform_body(human))}, local=local,
    )
    check(not local.get("title"),
          "D1 a document without an H1 yields no local title")
    check(not receipt["ok"],
          "D2 the gate still refuses a title-less local document")


def at_201_crlf_materialization_is_faithful() -> None:
    print("=== AT-201: a CRLF platform body must materialize without line doubling ===")
    human = long_human_body()
    crlf_body = platform_body(human).replace("\n", "\r\n")
    path = materialize(crlf_body)
    raw = path.read_bytes()
    check(b"\r\r\n" not in raw,
          "E1 materialization does not emit \\r\\r\\n")
    local_count = len(human_lines(path.read_text(encoding="utf-8"), TITLE))
    platform_count = len(human_lines(crlf_body, TITLE))
    check(local_count == platform_count,
          f"E2 local human body keeps the platform line count ({local_count} vs {platform_count})")


def at_202_lf_materialization_unchanged() -> None:
    print("=== AT-202: an LF platform body must keep its current behaviour ===")
    human = long_human_body()
    lf_body = platform_body(human)
    path = materialize(lf_body)
    raw = path.read_bytes()
    check(b"\r\r\n" not in raw,
          "F1 LF materialization does not emit \\r\\r\\n")
    local_count = len(human_lines(path.read_text(encoding="utf-8"), TITLE))
    platform_count = len(human_lines(lf_body, TITLE))
    check(local_count == platform_count,
          f"F2 LF local human body matches the platform line count ({local_count} vs {platform_count})")


def main() -> int:
    print("raw-20261204T124211Z source: " + str(SRC))
    at_101_long_body_reconciles()
    at_102_real_drift_still_blocks()
    at_103_comments_survive_the_projection()
    at_104_missing_h1_still_diagnosed()
    at_201_crlf_materialization_is_faithful()
    at_202_lf_materialization_unchanged()
    print("SUMMARY: " + str(OK) + " ok, " + str(BAD) + " failed")
    return 1 if BAD else 0


if __name__ == "__main__":
    raise SystemExit(main())
