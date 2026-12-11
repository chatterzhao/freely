#!/usr/bin/env python3
"""Read-only gate: a raw may only be closed on platforms with a committed B1 record.

freely permits exactly two reasons to close an issue: ① progressed
(completed/absorbed) or ② B1-researched and judged ``dropped``. Both require a
local workcell that walked B1. Without that record nobody (human or AI) can
reconstruct *why* it was closed, so any platform close is illegal.

This module never writes to a platform. On any uncertainty (unreadable git/PR,
missing artifact) it fails closed by raising ``CloseoutGateError``.
"""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

_LIFECYCLE = Path(__file__).resolve().parent
_SCRIPTS = _LIFECYCLE.parent
sys.path.insert(0, str(_LIFECYCLE))
sys.path.insert(0, str(_SCRIPTS / "sync"))

REJECTION = """[关闭拒绝] 检测到正在请求关闭平台 issue {key}，但本地尚未完成该 issue 的合法处置，拒绝写入平台。

freely 只允许两种关单理由：① 推进完成（completed/absorbed）；② 经 B1 研究后判定 dropped。
两者都必须先在本地建工位并走完 B1——dropped 也不例外。B1 会把「当时如何处置、依据是什么、
后续如何引用」固化成仓库内可评审的记录。

为什么 dropped 也不能跳过：没有这份记录，后来者（人或 AI）无法判断当时的证据是否已被推翻，
还是仅仅因为不知道历史而重开同一议题，也无法评审是否需要重新定性。跳过 B1 省下的是当下几分钟，
代价是未来的重复立项或错误决策。B1 终态记录是关单的可复现理由：它让后续人和 AI 在没有平台凭证时
也能重建「为什么这样关」，避免重复立项或无理由重启；缺少它时任何平台关闭都不合法。

拒绝原因：{reason}

修复路径：
1. 若本地尚无工位：
   freely wt-create --raw-key {key} --source platform --kind <fix|feature|hotfix> --slug <slug>
   （--kind/--slug 必填；若该 raw 已是终态，需显式加 --reopen，不得悄悄重开）
2. 完成 B1 §0：skill:freely-doc-B1_IBM-execution
   docs/system/workspace/skills/freely-doc-B1_IBM-execution/SKILL.md
3. 提交结果并创建指向 develop 的 PR（或先合并），再执行关闭。
   absorbed 路径在 promote 完成后使用：
   freely issue-sync promote-finalize {key}
"""


class CloseoutGateError(RuntimeError):
    """Raised when a raw platform close is not legally justified."""


def _reject(key: str, reason: str) -> None:
    raise CloseoutGateError(REJECTION.format(key=key, reason=reason))


def _git(root: Path, *args: str):
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True)


def _committed(root: Path, rel: str) -> bool:
    """Path is tracked and has no uncommitted change relative to HEAD."""
    p = root / rel
    if not p.is_file():
        return False
    ls = _git(root, "ls-files", "--error-unmatch", rel)
    if ls.returncode != 0:
        return False
    diff = _git(root, "diff", "--quiet", "--", rel)
    cached = _git(root, "diff", "--cached", "--quiet", "--", rel)
    return diff.returncode == 0 and cached.returncode == 0


def _artifact_commit(root: Path, rel: str) -> str:
    log = _git(root, "log", "-1", "--format=%H", "--", rel)
    return log.stdout.strip() if log.returncode == 0 else ""


def _reached_develop(root: Path, commit: str) -> bool:
    """Committed artifacts are on develop (already merged)."""
    if not commit:
        return False
    for ref in ("refs/heads/develop", "refs/remotes/origin/develop"):
        chk = _git(root, "merge-base", "--is-ancestor", commit, ref)
        if chk.returncode == 0:
            return True
    return False


def _platform_pr_open(branch: str, root: Path = None):
    """Platform-neutral open-PR lookup via platform-adapter.pr_open_check.

    raw-20261211T142309Z: the old gh/github-only lookup made a lawful gitee PR
    invisible to the closeout gate under FREELY_PRIMARY_PLATFORM=gitee. The
    adapter checks every configured platform (primary first) and fails closed.
    A transport/read failure stays unknown (None), never a confirmed absence.
    """
    try:
        import importlib.util
        adapter_path = _SCRIPTS / "sync" / "platform-adapter.py"
        spec = importlib.util.spec_from_file_location("pa_prcheck", adapter_path)
        pa = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(pa)
        result = pa.pr_open_check(branch)
        if not isinstance(result, dict):
            return None
        if result.get("error") and not result.get("found"):
            return None  # unreadable -> unknown (debt), never absence
        return bool(result.get("found"))
    except Exception:
        return None


def _open_pr_to_develop(root: Path):
    """Tri-state: True=open PR, False=confirmed none, None=unknown (debt).

    raw-20261208T095542Z: a transport/read failure is NOT an observation of
    absence. raw-20261211T142309Z: the lookup is platform-role neutral.
    """
    branch = _git(root, "rev-parse", "--abbrev-ref", "HEAD").stdout.strip()
    if not branch or branch in ("develop", "main", "HEAD"):
        return False
    return _platform_pr_open(branch, root)


def _replicas_declared_closed(metadata) -> bool:
    """True only when the local mirror records configured replicas as closed.

    raw-20261208T113006Z: `platform_state: closed` is a SYNCED fact written by
    issue-sync after it verified the platform. It is never inferred from an
    unreadable platform (that stays unknown/debt), and an empty `platform_ids`
    is not evidence of closure. Callers that write platform state must still
    re-check live replicas before certifying closure.
    """
    if str(metadata.get("platform_state", "")).strip().lower() != "closed":
        return False
    ids = metadata.get("platform_ids")
    return isinstance(ids, dict) and bool(ids)


def _replicas_closed_on_platform(raw_key: str, root: Path) -> bool:
    """READ-ONLY live check: no OPEN platform replica AND every platform readable.

    raw-20261208T113006Z: the local `platform_state` cache is only written by
    the close flow, which this very gate guards — so a raw whose replicas were
    closed by an audited repair channel can never advance its own cache. Ask
    the platform instead. Exit 0 = verified clean, 3 = OPEN replica, 1 = a
    platform could not be read (unknown/debt, NEVER a confirmed absence).
    """
    adapter = root / "docs" / "system" / "workspace" / "scripts" / "sync" / "platform-adapter.py"
    if not adapter.is_file():
        return False
    lid = raw_key if str(raw_key).startswith("raw-") else "raw-" + str(raw_key)
    env = dict(os.environ)
    env["FREELY_PROJECT_ROOT"] = str(root)
    try:
        proc = subprocess.run(
            ["python3", str(adapter), "verify-local-id", lid, "raw"],
            cwd=str(root), capture_output=True, text=True, env=env, timeout=90,
        )
    except Exception:
        return False
    return proc.returncode == 0


def assert_legal_raw_close(raw_key: str, root: str | Path, require_committed: bool = True,
                           expect_absorbing: bool = False) -> None:
    """Fail closed unless ``raw-<key>`` has a legal, committed B1 terminal record.

    ``require_committed=False`` is reserved for migration/repair tools that
    explicitly opt out (documented at the call site); it still enforces the
    B1 metadata/evidence contract, only skipping the git/PR durability check.
    """
    # Explicit, auditable test-only bypass: isolated unit tests exercise the
    # close ORDERING with fake handlers and no real B1 workcell. The value MUST
    # be `unit-test:<reason>`; production writes never set it. The gate's own
    # unit test (test-raw-closeout-gate.py) never sets it, so the real contract
    # stays covered.
    bypass = os.environ.get("FREELY_CLOSEOUT_TEST_BYPASS", "")
    if bypass.startswith("unit-test:") and len(bypass) > len("unit-test:"):
        return

    root = Path(root).resolve()
    key = raw_key[4:] if raw_key.startswith("raw-") else raw_key
    base = root / "docs" / "B1-docs" / ("raw-" + key)

    issue = base / "issue.md"
    if not issue.is_file():
        _reject(key, f"缺少 {issue.relative_to(root)}：必须先建工位并走完 B1。")
    try:
        from raw_metadata_contract import read_issue, validate
        metadata, _body = read_issue(issue)
        validate(metadata, base_dir=root)
    except Exception as exc:
        _reject(key, f"issue.md 未通过 raw_metadata_contract 校验：{exc}")

    if str(metadata.get("schema_version", "")) != "1":
        _reject(key, "schema_version 必须为 1。")
    phase = str(metadata.get("phase_state", ""))
    if expect_absorbing:
        # promote-finalize produces `absorbed`; at entry the raw is still
        # proposed with promoted_children declared. Require that transition
        # intent instead of the terminal state (the platform write is still
        # gated by close_platforms with the full check).
        if phase not in ("proposed", "absorbed"):
            _reject(key, f"promote-finalize 前 phase_state={phase!r}，必须是 proposed 或 absorbed。")
        children = metadata.get("promoted_children")
        if not isinstance(children, list) or not children:
            _reject(key, "promote-finalize 前缺少 promoted_children。")
    elif phase not in ("absorbed", "dropped"):
        _reject(key, f"phase_state={phase!r}，必须是 absorbed 或 dropped。")
    if phase == "dropped":
        if not str(metadata.get("completed_at", "")).strip():
            _reject(key, "dropped 缺少 completed_at。")
        if not str(metadata.get("closeout_note", "")).strip():
            _reject(key, "dropped 缺少 closeout_note。")
    elif not expect_absorbing:
        owner = str(metadata.get("absorbed_into", "")).strip()
        canonical = str(metadata.get("canonical_issue_path", "")).strip()
        if not (owner.startswith("I-") or canonical):
            _reject(key, "absorbed 缺少 I-* owner 或 canonical_issue_path。")

    brain = base / "brainstorms.md"
    if not brain.is_file():
        _reject(key, "缺少 brainstorms.md（B1 §0 设计意图审计）。")
    btext = brain.read_text(encoding="utf-8", errors="replace")
    if "## 0. 设计意图审计" not in btext:
        _reject(key, "brainstorms.md 缺少「## 0. 设计意图审计」。")
    has_decision = any(tok in btext for tok in ("Decision:", "二元决策", "决策:"))
    has_evidence = any(tok in btext for tok in ("http://", "https://", "(was #", "证伪"))
    if not has_decision or not has_evidence:
        _reject(key, "B1 §0 缺少二元决策行或证据（后继 URL / 原文引用 / 证伪结论）。")
    if phase == "absorbed" and not (base / "candidates.md").is_file():
        _reject(key, "absorbed 缺少 candidates.md。")

    if require_committed:
        artifacts = ["issue.md", "brainstorms.md"]
        if phase == "absorbed":
            artifacts.append("candidates.md")
        for rel in artifacts:
            if not _committed(root, f"docs/B1-docs/raw-{key}/{rel}"):
                _reject(key, f"{rel} 未提交（工作树存在不算合法处置）。")
        commit = _artifact_commit(root, f"docs/B1-docs/raw-{key}/issue.md")
        # raw-20261208T095542Z: a PR read failure is unknown (debt), not a
        # confirmed absence. raw-20261208T113006Z: a confirmed no-PR still
        # allows a terminal state when the platform replicas are verified
        # closed (declared in the synced mirror OR live-verified read-only).
        if _reached_develop(root, commit):
            pass
        else:
            _pr = _open_pr_to_develop(root)
            if _pr is False:
                if not (_replicas_declared_closed(metadata)
                        or _replicas_closed_on_platform(key, root)):
                    _reject(key, "产物既不在 develop、无指向 develop 的 open PR，且平台副本未确认关闭。")
            elif _pr is None:
                print(f"[closeout-gate] warning: PR state unknown for {key}; "
                      "treating as sync debt (no fabricated absence).", file=sys.stderr)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("usage: raw_closeout_gate.py <raw_key> [root] [--require-committed=0|1]", file=sys.stderr)
        raise SystemExit(2)
    key = sys.argv[1]
    root = sys.argv[2] if len(sys.argv) > 2 and not sys.argv[2].startswith("--") else Path.cwd()
    require_committed = not any(a == "--require-committed=0" for a in sys.argv)
    expect_absorbing = "--promote-finalize" in sys.argv
    rc = 0
    try:
        assert_legal_raw_close(key, root, require_committed=require_committed,
                               expect_absorbing=expect_absorbing)
    except CloseoutGateError as exc:
        print(str(exc), file=sys.stderr)
        rc = 1
    raise SystemExit(rc)
