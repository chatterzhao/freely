#!/usr/bin/env python3
"""AT-001~AT-003 — `freely feedback relabel` (raw-20261210T102705Z).

RED before implementation: `feedback relabel` is unregistered and
`scripts/sync/relabel_raw.py` does not exist, so every check fails.

GREEN after implementation: the thin `relabel)` dispatch exists, and the module
writes severity/kind to the platform body (+ severity label) and to the local
issue.md, while failing closed on cross-platform severity conflicts.

Run: python3 docs/system/workspace/scripts/tests/test-feedback-relabel.py -v
Prints "OK (3 tests)" on success.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent.parent.parent.parent
SRC = Path(os.environ.get("RELABEL_SOURCE_ROOT", str(REPO))).resolve()

STUB_ADAPTER = r'''import json, os
_LOG = os.environ.get("RELABEL_STUB_LOG", "")
def _log(event):
    if _LOG:
        with open(_LOG, "a") as fh:
            fh.write(json.dumps(event) + "\n")
_STATE = json.loads(os.environ.get("RELABEL_STUB_STATE", "{}"))
def search_raw_issue(raw_key):
    return _STATE.get("search", {})
def fetch_issue(platform, issue_id):
    return _STATE.get("replicas", {}).get(platform, {})
def severity_from_replicas(readable):
    values = {}
    for plat, info in readable.items():
        found = set()
        for label in info.get("labels") or []:
            name = str(label).strip().lower()
            if name.startswith("severity/"):
                v = name.split("/", 1)[1].upper()
                if v in ("P0", "P1", "P2"):
                    found.add(v)
        values[plat] = found
    distinct = set().union(*values.values()) if values else set()
    if len(distinct) > 1:
        raise ValueError("severity label conflict: %r" % (values,))
    return (next(iter(distinct)) if distinct else None), []
class _Handler:
    def update_issue(self, issue_id, title="", body=""):
        _log({"call": "update_issue", "issue_id": issue_id, "title": title, "body": body})
        return {"status": "updated"}
    def add_label(self, issue_id, label):
        _log({"call": "add_label", "issue_id": issue_id, "label": label})
        return {"status": "updated"}
    def remove_label(self, issue_id, label):
        _log({"call": "remove_label", "issue_id": issue_id, "label": label})
        return {"status": "unlabelled"}
def _handler_for(platform):
    return _Handler()
def _safe(fn, *a, **k):
    return fn(*a, **k)
'''

ISSUE_MD = """---
schema_version: '1'
local_id: raw-{key}
kind: raw
phase_state: proposed
severity: P2
platform_ids:
  github:
    issue_id: '5296'
  gitee:
    issue_id: IL1Y77
created_at: '2026-12-10T10:27:06Z'
updated_at: '2026-12-10T10:27:06Z'
---

workflow_kind: feature

# feat: raw issue 创建后无法改 severity/kind

## 现状
无法重分类。
"""


def _make_fixture(key: str) -> tuple[Path, Path]:
    root = Path(tempfile.mkdtemp(prefix="freely-relabel."))
    ws = root / "docs" / "system" / "workspace"
    (ws / "scripts" / "sync").mkdir(parents=True)
    # copy the real contract + module under test, stub only the platform boundary
    for name in ("issue_create_contract.py", "relabel_raw.py"):
        src = SRC / "docs" / "system" / "workspace" / "scripts" / "sync" / name
        shutil.copy(src, ws / "scripts" / "sync" / name)
    (ws / "scripts" / "sync" / "platform-adapter.py").write_text(STUB_ADAPTER)
    issue_dir = root / "docs" / "B1-docs" / f"raw-{key}"
    issue_dir.mkdir(parents=True)
    (issue_dir / "issue.md").write_text(ISSUE_MD.format(key=key))
    return root, ws / "scripts" / "sync" / "relabel_raw.py"


def _run(module: Path, root: Path, args: list[str], state: dict) -> tuple[int, str, list]:
    log = root / "stub-log.jsonl"
    log.write_text("")
    env = dict(os.environ)
    env.update({
        "RELABEL_STUB_LOG": str(log),
        "RELABEL_STUB_STATE": json.dumps(state),
    })
    proc = subprocess.run(
        [sys.executable, str(module), *args, "--project", str(root)],
        env=env, capture_output=True, text=True, timeout=120,
    )
    calls = []
    if log.exists():
        for line in log.read_text().splitlines():
            if line.strip():
                try:
                    calls.append(json.loads(line))
                except Exception:
                    pass
    return proc.returncode, proc.stdout + proc.stderr, calls


def check_static() -> list[str]:
    fails = []
    freely = (SRC / "docs" / "system" / "workspace" / "scripts" / "runtime" / "freely").read_text(encoding="utf-8")
    if "relabel)" in freely and "relabel_raw.py" in freely:
        pass
    else:
        fails.append("freely has no `relabel)` dispatch to relabel_raw.py")
    mod = SRC / "docs" / "system" / "workspace" / "scripts" / "sync" / "relabel_raw.py"
    if mod.is_file() and "def relabel(" in mod.read_text(encoding="utf-8"):
        pass
    else:
        fails.append("scripts/sync/relabel_raw.py missing or has no relabel()")
    return fails


def check_severity_and_kind() -> list[str]:
    fails = []
    key = "20261210T102705Z"
    root, module = _make_fixture(key)
    try:
        state = {
            "search": {"github": {"issue_number": "5296"}, "gitee": {"issue_number": "IL1Y77"}},
            "replicas": {
                "github": {"title": "feat: x", "body": "workflow_kind: feature\n\nbody\n", "labels": ["kind/raw", "severity/P2"]},
                "gitee": {"title": "feat: x", "body": "workflow_kind: feature\n\nbody\n", "labels": ["kind/raw", "severity/P2"]},
            },
        }
        rc, out, calls = _run(module, root, ["--raw-key", key, "--severity", "P1"], state)
        if rc != 0:
            return [f"severity relabel rc={rc}: {out[-400:]}"]
        bodies = [c for c in calls if c.get("call") == "update_issue"]
        if not bodies:
            fails.append("severity relabel issued no update_issue")
        else:
            if "'severity': 'P1'" in bodies[0]["body"] or '"severity": "P1"' in bodies[0]["body"] or "severity: P1" in bodies[0]["body"]:
                pass
            else:
                fails.append(f"platform body missing updated severity P1: {bodies[0]['body'][:200]!r}")
        adds = [c for c in calls if c.get("call") == "add_label" and c.get("label") == "severity/P1"]
        if not adds:
            fails.append("severity relabel did not add severity/P1 label")
        removes = [c for c in calls if c.get("call") == "remove_label" and "severity/" in c.get("label", "")]
        if not removes:
            fails.append("severity relabel did not remove old severity label")
        # local issue.md severity promoted
        local = (root / "docs" / "B1-docs" / f"raw-{key}" / "issue.md").read_text(encoding="utf-8")
        if "severity: P1" not in local:
            fails.append("local issue.md severity not updated to P1")

        # kind relabel updates workflow_kind marker in body + local
        rc2, out2, calls2 = _run(module, root, ["--raw-key", key, "--kind", "fix"], state)
        if rc2 != 0:
            fails.append(f"kind relabel rc={rc2}: {out2[-300:]}")
        else:
            bodies2 = [c for c in calls2 if c.get("call") == "update_issue"]
            if not bodies2 or "workflow_kind: fix" not in bodies2[0]["body"]:
                fails.append("kind relabel did not update platform body workflow_kind to fix")
            local2 = (root / "docs" / "B1-docs" / f"raw-{key}" / "issue.md").read_text(encoding="utf-8")
            if "workflow_kind: fix" not in local2:
                fails.append("kind relabel did not update local workflow_kind to fix")
    finally:
        shutil.rmtree(root, ignore_errors=True)
    return fails


def check_conflict() -> list[str]:
    key = "20261210T102705Z"
    root, module = _make_fixture(key)
    try:
        state = {
            "search": {"github": {"issue_number": "5296"}, "gitee": {"issue_number": "IL1Y77"}},
            "replicas": {
                "github": {"title": "t", "body": "workflow_kind: fix\n\nb\n", "labels": ["kind/raw", "severity/P0"]},
                "gitee": {"title": "t", "body": "workflow_kind: fix\n\nb\n", "labels": ["kind/raw", "severity/P1"]},
            },
        }
        rc, out, calls = _run(module, root, ["--raw-key", key, "--severity", "P2"], state)
        fails = []
        if rc == 0:
            fails.append("conflicting severity labels did NOT fail closed (rc=0)")
        writes = [c for c in calls if c.get("call") in ("update_issue", "add_label", "remove_label")]
        if writes:
            fails.append(f"conflict path still wrote to platform: {writes}")
        return fails
    finally:
        shutil.rmtree(root, ignore_errors=True)


def main() -> int:
    checks = [
        ("static: feedback relabel dispatch + module", check_static),
        ("behavior: severity + kind relabel writes", check_severity_and_kind),
        ("behavior: severity conflict fails closed", check_conflict),
    ]
    failures = 0
    for label, fn in checks:
        try:
            errs = fn() or []
        except Exception as exc:  # noqa: BLE001
            errs = [f"{type(exc).__name__}: {exc}"]
        if errs:
            failures += 1
            print(f"[FAIL] {label}")
            for e in errs:
                print(f"       - {e}")
        else:
            print(f"[ok] {label}")
    if failures:
        print(f"\nFAILED ({failures} of {len(checks)} checks)")
        return 1
    print(f"\nOK ({len(checks)} tests)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
