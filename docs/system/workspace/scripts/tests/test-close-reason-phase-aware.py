#!/usr/bin/env python3
"""AT-001 / AT-002 / AT-003 for raw-20261129T083916Z / I-20261129T083916Z-A.

A dropped raw must reach the platform as ``not planned`` (never ``completed``),
and the strict close path must keep its all-platform-gated certification: a
single-platform failure returns 3, leaves the local ``platform_state`` alone,
and a retry can succeed.  This file pins the three layers that decide that:

  adapter  — ``close_local_id`` forwards ``close_reason`` to the handler, a
             mixed outcome is exit code 3, a retry is 0, and an unreadable
             platform is ``error`` (never ``absent``).
  effect   — ``close_platforms`` derives the reason from the local phase, puts
             it on the adapter argv, and only certifies rc 0.
  argv     — ``close-local-id <local_id> <json> [kind] [reason]`` is the
             contract, and ``cmd-close.sh`` no longer passes ``"completed"``
             in the kind slot.

Everything runs against stubs: no platform is read and none is written.

Usage:
  python3 docs/system/workspace/scripts/tests/test-close-reason-phase-aware.py [--source-dir DIR]
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

OK = 0
FAIL = 0


def check(name: str, cond: bool, detail: str = "") -> None:
    global OK, FAIL
    if cond:
        OK += 1
        print(f"ok   {name}")
    else:
        FAIL += 1
        print(f"FAIL {name}" + (f" — {detail}" if detail else ""))


def load_module(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        return None
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    try:
        spec.loader.exec_module(module)
    except Exception as exc:  # noqa: BLE001 - reported as a failed check
        print(f"FAIL import {path} — {exc}")
        return None
    return module


class FakeHandler:
    def __init__(self, name: str, outcome: dict):
        self.name = name
        self.outcome = outcome
        self.seen: list[tuple[str, str]] = []

    def close_issue(self, issue_id, close_reason="", comment_body=""):
        self.seen.append((issue_id, close_reason))
        return dict(self.outcome)


def block_after(text: str, marker: str, stops: tuple[str, ...]) -> str:
    start = text.find(marker)
    if start < 0:
        return ""
    rest = text[start + len(marker):]
    cut = len(rest)
    for stop in stops:
        index = rest.find(stop)
        if 0 <= index < cut:
            cut = index
    return rest[:cut]


def fixture_dropped(root: Path, key: str = "raw-20260725T072209Z") -> Path:
    source = root / f"docs/B1-docs/{key}/issue.md"
    return source


def write_variant(source_text: str, target: Path, **overrides: str) -> Path:
    text = source_text
    for field, value in overrides.items():
        text = re.sub(rf"^{field}:.*$", f"{field}: {value}", text, count=1, flags=re.M)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8")
    return target


class StubRun:
    def __init__(self, scripted):
        self.scripted = list(scripted)
        self.calls: list[list[str]] = []

    def __call__(self, argv, **kwargs):
        self.calls.append([str(part) for part in argv])
        rc, payload = self.scripted.pop(0)
        return subprocess.CompletedProcess(argv, rc, json.dumps(payload), "")


def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except OSError:
        return ""


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-dir", default="")
    args = parser.parse_args()
    root = Path(args.source_dir).resolve() if args.source_dir else Path(__file__).resolve().parents[5]

    scripts = root / "docs/system/workspace/scripts"
    adapter_path = scripts / "sync/platform-adapter.py"
    effects_path = scripts / "lifecycle/raw_lifecycle_effects.py"

    # ── adapter layer (AT-001) ────────────────────────────────────────────
    adapter = load_module(adapter_path, "adapter_under_test")
    check("adapter module loads", adapter is not None, str(adapter_path))
    if adapter is not None:
        truth = {"ok": True, "replicas": {"github": [{"issue_id": "4075"}],
                                          "gitee": [{"issue_id": "IK3YJ0"}]}}
        github = FakeHandler("github", {"status": "closed"})
        gitee = FakeHandler("gitee", {"status": "error", "error": "boom"})
        handlers = {"github": github, "gitee": gitee}

        adapter.configured_platforms = lambda: ["github", "gitee"]
        adapter.find_open_replicas_by_local_id = lambda local_id, kind="linked": truth
        adapter._handler_for = lambda platform: handlers.get(platform)

        partial = adapter.close_local_id("raw-20260725T072209Z",
                                         {"github": {"issue_id": "4075"}}, "not planned", "raw")
        check("dropped close reports the failing platform as error",
              partial.get("gitee", {}).get("status") == "error", str(partial))
        check("dropped close keeps the healthy platform closed",
              partial.get("github", {}).get("status") == "closed", str(partial))
        check("partial outcome exits 3",
              adapter._close_local_id_exit_code(partial) == 3,
              str(adapter._close_local_id_exit_code(partial)))
        check("dropped reason reaches the handler",
              bool(github.seen) and github.seen[0][1] == "not planned", str(github.seen))

        handlers["gitee"] = FakeHandler("gitee", {"status": "closed"})
        retried = adapter.close_local_id("raw-20260725T072209Z",
                                        {"github": {"issue_id": "4075"}}, "not planned", "raw")
        check("retry after a partial closes both platforms",
              all(item.get("status") == "closed" for item in retried.values()), str(retried))
        check("retry outcome exits 0",
              adapter._close_local_id_exit_code(retried) == 0,
              str(adapter._close_local_id_exit_code(retried)))

        absorbed_handler = FakeHandler("github", {"status": "closed"})
        handlers["github"] = absorbed_handler
        adapter.configured_platforms = lambda: ["github"]
        adapter.close_local_id("raw-20260725T072209Z", {}, "completed", "raw")
        check("absorbed reason stays completed",
              bool(absorbed_handler.seen) and absorbed_handler.seen[0][1] == "completed",
              str(absorbed_handler.seen))

        adapter.configured_platforms = lambda: ["github", "gitee"]
        adapter.find_open_replicas_by_local_id = lambda local_id, kind="linked": {
            "ok": False, "degraded": [{"platform": "gitee", "error": "unreachable"}]}
        unreadable = adapter.close_local_id("raw-20260725T072209Z", {}, "not planned", "raw")
        check("unreadable platform is error, never absent",
              all(item.get("status") == "error" for item in unreadable.values()), str(unreadable))
        check("unreadable outcome is not certifiable",
              adapter._close_local_id_exit_code(unreadable) != 0,
              str(adapter._close_local_id_exit_code(unreadable)))

    # ── effect layer (AT-002) ─────────────────────────────────────────────
    sys.path.insert(0, str(scripts / "lifecycle"))
    effects = load_module(effects_path, "effects_under_test")
    # `effects.subprocess` IS this module object, so stubbing its `run` mutates
    # the process-wide attribute. Keep the real one and restore it afterwards,
    # otherwise the CLI probe below would silently hit the stub.
    real_run = subprocess.run
    check("effect module loads", effects is not None, str(effects_path))
    if effects is not None:
        source = fixture_dropped(root)
        check("dropped raw fixture exists", source.is_file(), str(source))
        if source.is_file():
            source_text = source.read_text(encoding="utf-8")
            with tempfile.TemporaryDirectory() as tmp:
                work = Path(tmp)
                issue = write_variant(source_text, work / "docs/B1-docs/raw-20260725T072209Z/issue.md")
                before = read_text(issue)

                stub = StubRun([
                    (3, {"github": {"status": "closed"}, "gitee": {"status": "error", "error": "boom"}}),
                    (0, {"github": {"status": "closed"}, "gitee": {"status": "closed"}}),
                ])
                effects.subprocess.run = stub

                code = effects.close_platforms([str(issue), str(work)])
                argv = stub.calls[0] if stub.calls else []
                check("dropped close argv carries the phase reason",
                      argv[-1:] == ["not planned"], str(argv[-3:]))
                check("dropped close argv keeps kind before reason",
                      argv[-2:-1] == ["raw"], str(argv[-3:]))
                check("partial close returns 3", code == 3, str(code))
                check("partial close leaves the metadata untouched",
                      read_text(issue) == before)

                code = effects.close_platforms([str(issue), str(work)])
                after = read_text(issue)
                check("retried close returns 0", code == 0, str(code))
                check("retried close certifies platform_state=closed",
                      re.search(r"^platform_state:\s*closed\s*$", after, re.M) is not None)
                check("dropped phase survives certification",
                      re.search(r"^phase_state:\s*dropped\s*$", after, re.M) is not None)
                check("dropped closeout note survives certification",
                      re.search(r"^closeout_note:\s*'?evidence-backed", after, re.M) is not None)

                absorbed_text = re.sub(r"^phase_state:.*$", "phase_state: absorbed",
                                       source_text, count=1, flags=re.M)
                absorbed_text = re.sub(r"^absorbed_into:.*$", "absorbed_into: I-20260101T000000Z-A",
                                       absorbed_text, count=1, flags=re.M)
                absorbed_issue = work / "docs/B1-docs/raw-20260807T120649Z/issue.md"
                write_variant(absorbed_text, absorbed_issue, local_id="raw-20260807T120649Z")
                stub_b = StubRun([(0, {"github": {"status": "closed"}, "gitee": {"status": "closed"}})])
                effects.subprocess.run = stub_b
                effects.close_platforms([str(absorbed_issue), str(work)])
                argv = stub_b.calls[0] if stub_b.calls else []
                check("absorbed close argv carries completed",
                      argv[-1:] == ["completed"], str(argv[-3:]))

                proposed_text = re.sub(r"^phase_state:.*$", "phase_state: proposed",
                                       source_text, count=1, flags=re.M)
                proposed_text = re.sub(r"^completed_at:.*$", "completed_at: ''",
                                       proposed_text, count=1, flags=re.M)
                proposed_text = re.sub(r"^closeout_note:.*$", "closeout_note: ''",
                                       proposed_text, count=1, flags=re.M)
                proposed_issue = work / "docs/B1-docs/raw-20261103T063348Z/issue.md"
                write_variant(proposed_text, proposed_issue, local_id="raw-20261103T063348Z")
                stub_c = StubRun([(0, {"github": {"status": "closed"}})])
                effects.subprocess.run = stub_c
                raised = False
                try:
                    effects.close_platforms([str(proposed_issue), str(work)])
                except Exception:  # noqa: BLE001 - non-terminal phase must fail
                    raised = True
                check("non-terminal phase never reaches the platform", raised and not stub_c.calls,
                      f"raised={raised} calls={stub_c.calls}")

    subprocess.run = real_run

    # ── argv contract (AT-003) ────────────────────────────────────────────
    adapter_text = read_text(adapter_path)
    close_block = block_after(adapter_text, 'a[1] == "close-local-id"', ('a[1] == "close-local-ids"',))
    check("close-local-id reads kind from slot 4", "a[4]" in close_block, close_block[:200])
    check("close-local-id reads reason from slot 5", "a[5]" in close_block, close_block[:200])
    check("adapter validates the reason", "_close_reason_arg" in adapter_text)

    close_sh = read_text(root / "bin/issue-sync.d/cmd-close.sh")
    check("cmd-close passes kind then reason",
          'close-local-id "$local_id" "$platform_ids" "$kind" "completed"' in close_sh,
          "cmd-close.sh still passes completed in the kind slot")

    # The probe uses a local id that has no replica anywhere: the check must be
    # about argv validation, never about closing a real issue. (A baseline run
    # against a REAL raw id proves the bug by writing to the platform — that is
    # exactly what this test must not do.)
    probe = subprocess.run(
        [sys.executable, str(adapter_path), "close-local-id", "raw-19700101T000000Z", "{}",
         "raw", "bogus_reason"],
        capture_output=True, text=True,
    )
    check("unsupported reason is rejected before any platform read",
          probe.returncode != 0 and "reason" in (probe.stdout + probe.stderr).lower(),
          f"rc={probe.returncode} out={probe.stdout[:120]} err={probe.stderr[:120]}")

    print(f"SUMMARY: {OK} ok, {FAIL} failed")
    return 1 if FAIL else 0


if __name__ == "__main__":
    raise SystemExit(main())
