#!/usr/bin/env python3
"""Regression tests for raw-20261207T072749Z: platform capability roles.

The platform set used to be an un-role'd collection: one flaky platform blocked
the whole lifecycle.  This issue redefines it as:

  * primary   - authoritative for issue facts, code push, PR, merge, claiming
  * intake    - issue entry only (read + best-effort write), never a fact source
  * ci        - capability role, optionally gating merge

Roles are opt-in: with no FREELY_PRIMARY_PLATFORM configured, behaviour is
byte-for-byte today's semantics.

AT-001 resolve_roles(): opt-in parsing and defaults
AT-002 reconcile(): intake read failure is unknown/debt, never blocking
AT-003 reconcile(): intake divergence is not a fact; primary still is
AT-004 reconcile(): primary missing + intake present = pending_migration
AT-005 reconcile(): primary unreadable = fail-closed (hard constraint)
AT-006 reconcile(): legacy (no role) behaviour unchanged
AT-007 search_raw_issue(): non-dict handler result preserved as unknown

Usage: python3 test-platform-capability-roles.py [at-001|...|at-007]
"""
from __future__ import annotations

import argparse
import importlib.util
import os
import sys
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


def find_root(start: Path) -> Path:
    for anc in [start] + list(start.parents):
        if (anc / ".git").exists():
            return anc
    return start


ROOT = find_root(Path(__file__).resolve())
SCRIPTS = ROOT / "docs/system/workspace/scripts"
SYNC = SCRIPTS / "sync"
LIFECYCLE = SCRIPTS / "lifecycle"
for p in (str(SYNC), str(LIFECYCLE)):
    if p not in sys.path:
        sys.path.insert(0, p)
os.environ.setdefault("FREELY_PROJECT_ROOT", str(ROOT))


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    # dataclass() introspects sys.modules[cls.__module__]; register before exec.
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def load_roles():
    """RED-safe: return (module_or_None, error)."""
    path = SYNC / "platform_roles.py"
    if not path.is_file():
        return None, "platform_roles.py missing"
    try:
        return load("platform_roles_072749", path), ""
    except Exception as exc:  # pragma: no cover - import failure is RED
        return None, f"{exc.__class__.__name__}: {exc}"


recon = load("raw_reconciliation_072749", LIFECYCLE / "raw_reconciliation.py")
adapter = load("platform_adapter_072749", SYNC / "platform-adapter.py")


def ok_replica(key: str, body: str = "same body") -> dict:
    return {"status": "ok", "raw_key": key, "title": f"[RAW-{key}] t",
            "body": body, "state": "open", "labels": ["kind/raw"], "comments": []}


def unknown_replica(reason: str = "TLS handshake timeout") -> dict:
    return {"status": "unknown", "error": reason, "reason": reason}


def try_reconcile(name: str, **kwargs) -> dict:
    """RED-safe: a missing role-aware reconcile() is a failed check, not a crash."""
    try:
        return recon.reconcile(**kwargs)
    except TypeError as exc:
        check(f"{name}: role-aware reconcile() available", False, str(exc))
        return {"ok": None, "decision": "unavailable", "debt": [], "degraded": [], "diagnostics": []}


def at001() -> int:
    roles, err = load_roles()
    check("platform_roles module importable", roles is not None, err)
    if roles is None:
        return 1
    legacy = roles.resolve_roles(["github", "gitee"], {})
    check("no FREELY_PRIMARY_PLATFORM => primary is None (opt-in)", legacy.primary is None, repr(legacy))
    check("legacy mode flag set", getattr(legacy, "legacy", True) is True, repr(legacy))
    full = roles.resolve_roles(
        ["gitee", "github"],
        {"FREELY_PRIMARY_PLATFORM": "gitee", "FREELY_INTAKE_PLATFORMS": "github",
         "FREELY_CI_PLATFORM": "github", "FREELY_CI_REQUIRED": "0"},
    )
    check("primary parsed", full.primary == "gitee", repr(full))
    check("intake parsed", full.intake == ("github",), repr(full))
    check("ci parsed", full.ci == "github", repr(full))
    check("ci_required=0 is false", full.ci_required is False, repr(full))
    required = roles.resolve_roles(
        ["gitee", "github"],
        {"FREELY_PRIMARY_PLATFORM": "gitee", "FREELY_CI_REQUIRED": "1"},
    )
    check("ci_required=1 is true", required.ci_required is True, repr(required))
    check("intake defaults to configured minus primary", required.intake == ("github",), repr(required))
    return 0 if FAIL == 0 else 1


def at002() -> int:
    receipt = try_reconcile("at-002",
        raw_key="20261207T072749Z",
        configured_platforms=["gitee", "github"],
        replicas={"gitee": ok_replica("20261207T072749Z"), "github": unknown_replica()},
        primary_platform="gitee", intake_platforms=["github"],
    )
    check("intake unknown does not block", receipt["ok"] is True, str(receipt["decision"]))
    check("intake unknown recorded as debt", any(
        d.get("platform") == "github" for d in receipt.get("debt", [])), str(receipt.get("debt")))
    check("intake unknown surfaced as degraded", any(
        d.get("scope") == "github" for d in receipt.get("degraded", [])), str(receipt.get("degraded")))
    return 0 if FAIL == 0 else 1


def at003() -> int:
    receipt = try_reconcile("at-003",
        raw_key="20261207T072749Z",
        configured_platforms=["gitee", "github"],
        replicas={"gitee": ok_replica("20261207T072749Z"),
                  "github": ok_replica("20261207T072749Z", "different body")},
        primary_platform="gitee", intake_platforms=["github"],
    )
    check("intake divergence does not block", receipt["ok"] is True, str(receipt["decision"]))
    check("intake divergence has no content_diverged diagnostic", not any(
        d.get("code") == "content_diverged" and d.get("scope") == "github"
        for d in receipt.get("diagnostics", [])), str(receipt.get("diagnostics")))
    return 0 if FAIL == 0 else 1


def at004() -> int:
    pending = try_reconcile("at-004-pending",
        raw_key="20261207T072749Z",
        configured_platforms=["gitee", "github"],
        replicas={"github": ok_replica("20261207T072749Z")},
        primary_platform="gitee", intake_platforms=["github"],
    )
    check("primary missing + intake present => allow", pending["ok"] is True, str(pending["decision"]))
    check("pending_migration flag set", pending.get("pending_migration") is True, str(pending))
    check("pending_migration recorded as debt", any(
        d.get("platform") == "gitee" and "migration" in str(d.get("reason", ""))
        for d in pending.get("debt", [])), str(pending.get("debt")))
    none = try_reconcile("at-004-none",
        raw_key="20261207T072749Z",
        configured_platforms=["gitee", "github"],
        replicas={},
        primary_platform="gitee", intake_platforms=["github"],
    )
    check("primary + intake both missing => block", none["ok"] is False, str(none["decision"]))
    return 0 if FAIL == 0 else 1


def at005() -> int:
    receipt = try_reconcile("at-005",
        raw_key="20261207T072749Z",
        configured_platforms=["gitee", "github"],
        replicas={"gitee": unknown_replica(), "github": ok_replica("20261207T072749Z")},
        primary_platform="gitee", intake_platforms=["github"],
    )
    check("primary unreadable => fail-closed", receipt["ok"] is False, str(receipt["decision"]))
    check("primary unreadable => block decision", receipt["decision"] == "block", str(receipt["decision"]))
    return 0 if FAIL == 0 else 1


def at006() -> int:
    receipt = recon.reconcile(
        raw_key="20261207T072749Z",
        configured_platforms=["github", "gitee"],
        replicas={"github": unknown_replica(), "gitee": ok_replica("20261207T072749Z")},
    )
    check("legacy: unknown replica blocks (no role config)", receipt["ok"] is False, str(receipt["decision"]))
    allowed = recon.reconcile(
        raw_key="20261207T072749Z",
        configured_platforms=["github", "gitee"],
        replicas={"github": unknown_replica(), "gitee": ok_replica("20261207T072749Z")},
        allow_degraded=True,
    )
    check("legacy: allow_degraded still works", allowed["ok"] is True, str(allowed["decision"]))
    check("legacy: no pending_migration field", "pending_migration" not in allowed, str(allowed))
    return 0 if FAIL == 0 else 1


def at007() -> int:
    class FakeHandler:
        name = "intake"

        def search_raw_issue(self, key):
            return None  # transport failure surfaced as non-dict

    original = adapter._handlers
    adapter._handlers = lambda: [FakeHandler()]
    try:
        result = adapter.search_raw_issue("20261207T072749Z")
    finally:
        adapter._handlers = original
    check("non-dict handler result preserved as unknown", "intake" in result, str(result))
    check("unknown entry carries status=unknown",
          result.get("intake", {}).get("status") == "unknown", str(result))
    return 0 if FAIL == 0 else 1


def at008() -> int:
    original_configured = adapter.configured_platforms
    keys = ("FREELY_PRIMARY_PLATFORM", "FREELY_INTAKE_PLATFORMS")
    saved = {k: os.environ.get(k) for k in keys}
    adapter.configured_platforms = lambda: ["gitee", "github"]
    try:
        for k in keys:
            os.environ.pop(k, None)
        legacy_claim = adapter._claim_platforms()
        check("legacy claim covers all configured platforms", set(legacy_claim) == {"gitee", "github"}, str(legacy_claim))
        os.environ["FREELY_PRIMARY_PLATFORM"] = "gitee"
        os.environ["FREELY_INTAKE_PLATFORMS"] = "github"
        role_claim = adapter._claim_platforms()
        check("role claim covers only primary", role_claim == ["gitee"], str(role_claim))
    finally:
        adapter.configured_platforms = original_configured
        for k in keys:
            if saved[k] is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = saved[k]
    return 0 if FAIL == 0 else 1


def at009() -> int:
    lifecycle = load("pr_lifecycle_072749", SYNC / "pr_lifecycle.py")
    ok_result = {"branch_state": "equal", "pr_state": "created"}
    bad_result = {"branch_state": "equal", "pr_state": "error"}
    legacy = lifecycle.aggregate_results(
        ["gitee", "github"], {"gitee": ok_result, "github": bad_result})
    check("legacy PR aggregation requires every platform", legacy["success"] is False, str(legacy))
    role = lifecycle.aggregate_results(
        ["gitee", "github"],
        {"gitee": ok_result, "github": bad_result},
        primary_platform="gitee", intake_platforms=["github"])
    check("role PR aggregation ignores intake failure", role["success"] is True, str(role))
    check("role PR aggregation records intake as non-gate", role["platforms"]["github"]["success"] is None, str(role))
    check("role PR aggregation keeps primary gate", role["platforms"]["gitee"]["success"] is True, str(role))
    return 0 if FAIL == 0 else 1


def at010() -> int:
    """Issue writes: create primary-only; update/close intake best-effort."""
    original_configured = adapter.configured_platforms
    original_handler = adapter._handler_for
    keys = ("FREELY_PRIMARY_PLATFORM", "FREELY_INTAKE_PLATFORMS")
    saved = {k: os.environ.get(k) for k in keys}
    calls: list[str] = []

    class Handler:
        def __init__(self, name):
            self.name = name

        def create_issue(self, *a, **k):
            calls.append(f"create:{self.name}")
            return {"status": "created", "issue_id": "1"}

        def update_issue(self, *a, **k):
            calls.append(f"update:{self.name}")
            return {"status": "updated"}

        def close_issue(self, *a, **k):
            calls.append(f"close:{self.name}")
            return {"status": "closed" if self.name == "gitee" else "error"}

    adapter.configured_platforms = lambda: ["gitee", "github"]
    adapter._handler_for = lambda p: Handler(p)
    try:
        os.environ["FREELY_PRIMARY_PLATFORM"] = "gitee"
        os.environ["FREELY_INTAKE_PLATFORMS"] = "github"
        created = adapter.create_issue("I-x", "t", "b")
        check("create writes only primary", calls == ["create:gitee"], str(calls))
        check("intake create explicitly skipped", created["github"]["status"] == "skipped", str(created))

        calls.clear()
        ids = {"gitee": {"issue_id": "1"}, "github": {"issue_id": "2"}}
        updated = adapter.update_issue("I-x", ids, "t", "b")
        check("update writes both primary and existing intake", set(calls) == {"update:gitee", "update:github"}, str(calls))
        check("intake update marked best_effort", updated["github"].get("best_effort") is True, str(updated))

        calls.clear()
        closed = adapter.close_issue("I-x", ids)
        check("close writes both primary and existing intake", set(calls) == {"close:gitee", "close:github"}, str(calls))
        check("intake close failure marked best_effort", closed["github"].get("best_effort") is True, str(closed))
        check("best_effort failure does not fail close exit", adapter._close_exit_code(closed) == 0, str(adapter._close_exit_code(closed)))
    finally:
        adapter.configured_platforms = original_configured
        adapter._handler_for = original_handler
        for k in keys:
            if saved[k] is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = saved[k]
    return 0 if FAIL == 0 else 1


def at011() -> int:
    """Source-level guard: GitHub issue writes must be detectable (A9)."""
    path = ROOT / "bin/issue-sync.d/lib-platform.sh"
    source = path.read_text(encoding="utf-8")
    start = source.find("_gh_update() {")
    check("_gh_update helper exists", start >= 0, str(path))
    if start < 0:
        return 1
    end = source.find("\n}", start)
    body = source[start:end if end > start else None]
    check("_gh_update no longer swallows errors with `|| true`", "|| true" not in body, body[:200])
    check("_gh_update returns non-zero on write failure", "return 1" in body, body[:200])
    check("_gh_update echoes fail on write failure", 'echo "fail"' in body, body[:200])
    return 0 if FAIL == 0 else 1


def at012() -> int:
    """Static guard: code distribution uses role helper, no all-remotes loop."""
    helper = ROOT / "docs/system/workspace/scripts/runtime/platform-roles.sh"
    check("platform-roles.sh helper exists", helper.is_file(), str(helper))
    src = helper.read_text(encoding="utf-8") if helper.is_file() else ""
    for fn in ("freely_platform_primary", "freely_platform_ci", "freely_platform_code_remotes"):
        check(f"helper defines {fn}", f"{fn}()" in src, fn)
    pm = (ROOT / "docs/system/workspace/scripts/worktree/pr-merge-guarded").read_text(encoding="utf-8")
    check("pr-merge-guarded sources role helper", "platform-roles.sh" in pm, "source missing")
    check("code remotes resolved by role", "freely_platform_code_remotes" in pm, "role helper unused")
    check("no literal all-remotes push loop", "pushing to all remotes" not in pm, "legacy all-remotes message remains")
    check("CI best-effort channel wired", "freely_ci_branch_push_best_effort" in pm, "CI channel not called")
    check("helper implements CI best-effort push", "CI push" in src and "debt, not blocking" in src, "CI channel missing in helper")
    return 0 if FAIL == 0 else 1


def at013() -> int:
    """Static guard: wt-close resolves authoritative remote by role."""
    wc = (ROOT / "docs/system/workspace/scripts/worktree/wt-close").read_text(encoding="utf-8")
    check("wt-close sources role helper", "platform-roles.sh" in wc, "source missing")
    check("authoritative remote resolved by role", "freely_platform_primary" in wc, "role helper unused")
    check("no hardcoded github/develop rev-parse", 'git rev-parse github/develop' not in wc, "hardcode remains")
    check("legacy other-platform sync gated by role", "Legacy only: sync other configured platforms" in wc, "gate missing")
    return 0 if FAIL == 0 else 1


def _make_role_fixture(base, primary, intake):
    """Build a throwaway git repo with origin(gitee)/github remotes + config.toml."""
    import subprocess
    proj = base / "proj"
    proj.mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "init", "-q", str(proj)], check=True)
    subprocess.run(["git", "-C", str(proj), "remote", "add", "origin",
                    "https://gitee.com/zhaoquan/freely"], check=True)
    subprocess.run(["git", "-C", str(proj), "remote", "add", "github",
                    "https://github.com/chatterzhao/freely"], check=True)
    fm = proj / ".freely"
    fm.mkdir()
    lines = []
    if primary:
        lines.append('FREELY_PRIMARY_PLATFORM = "%s"' % primary)
    if intake:
        lines.append('FREELY_INTAKE_PLATFORMS = "%s"' % intake)
    (fm / "config.toml").write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")
    return proj


def _call_roles(helper, proj):
    """Source platform-roles.sh and call helpers against proj; return parsed dict."""
    import subprocess
    script = (
        'source "%s"\n'
        'printf "PRIMARY=%%s\\n" "$(freely_platform_primary "%s")"\n'
        'printf "CI=%%s\\n" "$(freely_platform_ci "%s")"\n'
        'echo CODE_BEGIN\n'
        'freely_platform_code_remotes "%s"\n'
        'echo CODE_END\n'
    ) % (helper, proj, proj, proj)
    pr = subprocess.run(["bash", "-c", script], capture_output=True, text=True)
    res = {"rc": pr.returncode, "stderr": pr.stderr, "primary": "", "ci": "", "code": []}
    grab = False
    for ln in pr.stdout.splitlines():
        if ln.startswith("PRIMARY="):
            res["primary"] = ln[len("PRIMARY="):]
        elif ln.startswith("CI="):
            res["ci"] = ln[len("CI="):]
        elif ln == "CODE_BEGIN":
            grab = True
        elif ln == "CODE_END":
            grab = False
        elif grab:
            res["code"].append(ln)
    return res


def at014() -> int:
    """Runtime: primary/intake configured -> helpers resolve real git remote names."""
    import tempfile
    helper = ROOT / "docs/system/workspace/scripts/runtime/platform-roles.sh"
    check("AT-014 platform-roles.sh helper exists", helper.is_file(), str(helper))
    if not helper.is_file():
        return 1
    with tempfile.TemporaryDirectory() as td:
        proj = _make_role_fixture(Path(td), "gitee", "github")
        r = _call_roles(helper, proj)
        check("AT-014 primary resolves to real git remote 'origin'",
              r.get("primary") == "origin",
              "primary=%r stderr=%s" % (r.get("primary"), r.get("stderr", "")[:200]))
        check("AT-014 code remotes == ['origin']", r.get("code") == ["origin"],
              "code=%r" % (r.get("code"),))
        check("AT-014 intake github NOT in code remotes", "github" not in r.get("code", []),
              "code=%r" % (r.get("code"),))
        check("AT-014 ci empty when unconfigured", r.get("ci") == "", "ci=%r" % (r.get("ci"),))
    return 0 if FAIL == 0 else 1


def at015() -> int:
    """Legacy regression: no primary configured -> byte-for-byte legacy semantics."""
    import tempfile
    helper = ROOT / "docs/system/workspace/scripts/runtime/platform-roles.sh"
    if not helper.is_file():
        check("AT-015 platform-roles.sh helper exists", False, str(helper))
        return 1
    with tempfile.TemporaryDirectory() as td:
        proj = _make_role_fixture(Path(td), "", "")  # no primary -> legacy
        r = _call_roles(helper, proj)
        check("AT-015 legacy primary empty", r.get("primary") == "", "primary=%r" % (r.get("primary"),))
        check("AT-015 legacy code remotes == all non-all remotes",
              sorted(r.get("code", [])) == ["github", "origin"], "code=%r" % (r.get("code"),))
        check("AT-015 legacy ci empty", r.get("ci") == "", "ci=%r" % (r.get("ci"),))
    return 0 if FAIL == 0 else 1


CASES = {"at-001": at001, "at-002": at002, "at-003": at003, "at-004": at004,
         "at-005": at005, "at-006": at006, "at-007": at007, "at-008": at008,
         "at-009": at009, "at-010": at010, "at-011": at011,
         "at-012": at012, "at-013": at013,
         "at-014": at014, "at-015": at015}


def main() -> int:
    global OK, FAIL
    ap = argparse.ArgumentParser()
    ap.add_argument("case", nargs="?", default="")
    args = ap.parse_args()
    if args.case:
        fn = CASES.get(args.case)
        if fn is None:
            print(f"unknown case: {args.case}", file=sys.stderr)
            return 2
        return fn()
    rc = 0
    for name in CASES:
        FAIL = 0
        rc |= CASES[name]()
    print(f"SUMMARY: {OK} ok, {FAIL} failed")
    return 0 if rc == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
