#!/usr/bin/env python3
"""Unified platform adapter — Handler registry pattern.

How to add a new platform (e.g. GitLab):

  1. Subclass PlatformHandler:
     class GitLabHandler(PlatformHandler):
         name = "gitlab"
         def detect(self) -> bool: ...                    # mandatory
         def detect_repo(self) -> str: ...                # optional, for repo detection
         def create_issue(self, title, body) -> dict: ... # mandatory
         def close_issue(self, issue_number) -> dict: ... # mandatory
         # Override other methods as needed. Default: {"status":"error","error":"not implemented"}

  2. Register it:
     register(GitLabHandler())

  3. That's it. Every public function (create_issue, close_issue, search_raw_issue,
     create_pr, ...) automatically iterates all registered handlers via the registry.
     No if/elif chains to modify. No caller changes needed.

  Mandatory methods (abstract — must implement):
    name, detect, create_issue, close_issue

  Optional methods (override if platform supports it):
    add_comment, update_issue, get_issue_state, search_raw_issue, fetch_issue,
    create_pr, merge_pr, close_pr, get_assignees, set_assignee, list_open_issues

Usage:
  from platform_adapter import create_issue, close_issue, create_pr, ...
  result = create_issue(local_id="I-xxx", title="...", body="...")
  # -> {"github": {"issue_id": "42", ...}, "gitee": {"issue_id": "17", ...}}
"""
from __future__ import annotations
import concurrent.futures
import importlib.util
import json, os, random, re, shutil, subprocess, sys, time
import urllib.error
import urllib.parse
import urllib.request
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Optional

_ADAPTER_DIR = Path(__file__).resolve().parent
# #4743: platform identity comes ONLY from a canonical title prefix. A raw
# key mentioned in an issue body is a reference, not a replica; treating it as
# one made discover-raw report false ambiguity and blocked issue creation.
def is_identity_title(title: object, raw_key: str) -> bool:
    pattern = re.compile(r"^\[(?:RAW|I)-" + re.escape(str(raw_key or "")) + r"(?:-[A-Z])?\]\s",
                         re.IGNORECASE)
    return bool(pattern.match(str(title or "")))


def _identity_key_matches_title(title: object, needle: str) -> bool:
    """raw-20261211T141947Z: list-fallback must match by identity title only.

    ``needle`` is the search keyword (``raw-{key}``). Extract the canonical
    key and delegate to is_identity_title so body mentions never count as
    replicas (same contract as the GitHub/gitee server-side search path).
    """
    m = re.search(r"(?:raw|i)-(\d{8}T\d{6}Z)", str(needle or ""), re.IGNORECASE)
    if not m:
        return False
    return is_identity_title(title, m.group(1))


def issue_label_names(raw_labels) -> list[str]:
    """Normalize GitHub label objects / Gitee label names to lowercase names.

    raw-20261209T104345Z: the read channel used to drop labels, while the
    `doing` claim truth lives in labels. Every open-issue record must carry
    them in one canonical shape so consumers (scan) can filter reliably.
    """
    names: list[str] = []
    for item in (raw_labels or []):
        name = item.get("name", "") if isinstance(item, dict) else item
        name = str(name or "").strip().lower()
        if name and name not in names:
            names.append(name)
    return names


def open_issue_record(platform: str, issue: dict) -> dict:
    """Single record shape for all open-issue read paths (GraphQL/REST/CLI)."""
    state = issue.get("state", "open") or "open"
    return {
        "platform": platform,
        "title": issue.get("title", "") or "",
        "body": issue.get("body", "") or "",
        "state": str(state).upper(),
        "labels": issue_label_names(issue.get("labels")),
    }


_SCRIPTS_DIR = _ADAPTER_DIR.parent
_RUNTIME_DIR = _SCRIPTS_DIR / "runtime"
_LIFECYCLE_DIR = _SCRIPTS_DIR / "lifecycle"



def _assert_raw_close_legal(raw_key: str) -> None:
    """Fail closed before ANY platform close unless a committed B1 record exists.

    raw-20261208T074051Z: platform-adapter close paths used to bypass the
    lifecycle gate. This is the single choke point for all of them. Gate read
    failures raise (never silently permit).
    """
    import importlib.util
    gate_path = _LIFECYCLE_DIR / "raw_closeout_gate.py"
    if not gate_path.is_file():
        raise RuntimeError(f"[关闭拒绝] 闸门模块缺失：{gate_path}")
    spec = importlib.util.spec_from_file_location("raw_closeout_gate", gate_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    root = Path(os.environ.get("FREELY_PROJECT_ROOT", ""))
    if not root or not root.is_dir():
        wd = run_text(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True)
        root = Path(wd.stdout.strip()) if wd.returncode == 0 and wd.stdout.strip() else Path.cwd()
    try:
        module.assert_legal_raw_close(raw_key, root)
    except module.CloseoutGateError as exc:
        # CloseoutGateError carries the full actionable rejection text. Print
        # it verbatim (never a bare traceback) and abort before ANY platform
        # write (raw-20261208T074051Z).
        print(str(exc), file=sys.stderr)
        raise SystemExit(1)
# Single source of truth for git transport timeouts (#4250). A half-open
# network used to hang `git fetch` indefinitely and stall the whole guarded
# command for minutes with no diagnostic. Keep this in one place; do not
# sprinkle literals across the three git calls in fetch_branch_head().
GIT_FETCH_TIMEOUT_SECS = int(os.environ.get("FREELY_GIT_FETCH_TIMEOUT_SECS", "30"))
# raw-20261208T061941Z: enumeration reads must be time-bounded and configurable.
# They are a bounded degradation, never an unbounded retry loop.
GITEE_ENUM_TIMEOUT_SECS = 5.0


def gitee_enum_timeout_secs() -> float:
    raw = os.environ.get("GITEE_ENUM_TIMEOUT_SECS")
    if not raw:
        return GITEE_ENUM_TIMEOUT_SECS
    try:
        return float(raw)
    except ValueError as exc:
        raise ValueError(f"invalid GITEE_ENUM_TIMEOUT_SECS: {raw}") from exc


sys.path.insert(0, str(_ADAPTER_DIR))
sys.path.insert(0, str(_RUNTIME_DIR))
sys.path.insert(0, str(_LIFECYCLE_DIR))
_GITEE_RUNTIME_MODULE = None


def gitee_runtime():
    """Load gitee-issue.py once — the single source for auth/timeout policy.

    GiteeHandler._api is the PR-only transport; it must share the same Bearer
    header and `request_timeout_secs()` policy as `api_request` instead of
    keeping a divergent token-in-URL + hardcoded-20s implementation.
    """
    global _GITEE_RUNTIME_MODULE
    if _GITEE_RUNTIME_MODULE is None:
        spec = importlib.util.spec_from_file_location(
            "gitee_issue_runtime", _RUNTIME_DIR / "gitee-issue.py"
        )
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        _GITEE_RUNTIME_MODULE = module
    return _GITEE_RUNTIME_MODULE
from freely_user_env import value as freely_env_value
from freely_config import read_config
from platform_roles import resolve_roles
from raw_title_contract import (canonical_raw_title, find_local_heading,
                               is_canonical_raw_title, local_heading_title)
from utf8_text_io import configure_stdio, run_text as _run_text_raw
import github_credential

# ── Credential guidance (raw-20261208T111125Z / Gitee IL0H31) ──────────────
# REST API tokens are a different capability from SSH keys: a working SSH
# remote still cannot create an issue or PR. Every BLOCKING message below is
# deliberately actionable — it names where to get the token, the required
# scopes, where to put it, and the guided setup command. No token value is
# ever echoed.
CREDENTIAL_GUIDE = {
    "github": (
        "BLOCKING: GitHub API credential missing. "
        "Create a token at https://github.com/settings/personal-access-tokens/new "
        "(Contents/Issues/Pull requests/Metadata = Read and write; add Workflows for CI) "
        "or https://github.com/settings/tokens (repo), then set GITHUB_ACCESS_TOKEN "
        "in ~/.config/freely/credentials.env (chmod 600) or run `freely credentials-setup`."
    ),
    "gitee": (
        "BLOCKING: Gitee API credential missing. "
        "Create a token at https://gitee.com/profile/personal_access_tokens "
        "(projects/issues/pull_requests = Read and write), then set GITEE_ACCESS_TOKEN "
        "in ~/.config/freely/credentials.env (chmod 600) or run `freely credentials-setup`."
    ),
}


def credentials_doctor(platform: str) -> dict:
    """Read-only, fail-closed credential diagnosis for one platform.

    Returns ``{"ok": bool, "hint": str, "source": str}``. The hint is the
    canonical BLOCKING text for the platform, reused by detect_reason and by
    CLI-facing callers so guidance never drifts between surfaces.
    """
    hint = CREDENTIAL_GUIDE.get(platform, "BLOCKING: platform credential missing.")
    if platform == "gitee":
        for key in ("GITEE_ACCESS_TOKEN", "GITEE_TOKEN"):
            if os.environ.get(key) or freely_env_value(key):
                return {"ok": True, "hint": "", "source": f"env|credentials.env:{key}"}
        return {"ok": False, "hint": hint, "source": ""}
    if platform == "github":
        for key in ("GH_TOKEN", "GITHUB_TOKEN"):
            if os.environ.get(key):
                return {"ok": True, "hint": "", "source": f"env:{key}"}
        configured = freely_env_value("GITHUB_ACCESS_TOKEN")
        if configured:
            return {"ok": True, "hint": "", "source": "credentials.env:GITHUB_ACCESS_TOKEN"}
        return {"ok": False, "hint": hint, "source": ""}
    return {"ok": False, "hint": hint, "source": ""}


def credential_readiness(platforms: list[str] | None = None) -> dict:
    """Aggregate per-platform credential readiness (raw-20261208T162331Z).

    Returns ``{platform: {"ok": bool, "source": str, "hint": str}}`` for every
    configured platform. Read-only; no token value is ever returned. Reuses
    ``credentials_doctor`` as the single source of truth so guidance cannot
    drift between this aggregate and the handler detect paths.
    """
    targets = platforms if platforms is not None else configured_platforms()
    return {p: credentials_doctor(p) for p in targets}


# ══════════════════════════════════════════════
# Abstract PlatformHandler — new platform? subclass this.
# ══════════════════════════════════════════════

class PlatformHandler(ABC):
    # Read-channel health for the most recent list_open_issue_records() call.
    # A read FAILURE must never be reported as a clean empty list; handlers set
    # ok=False / error / partial=True so the aggregator can emit a degraded
    # marker instead of dropping the whole platform silently.
    read_health: dict = {"ok": True, "error": "", "partial": False}
    # Registry-owned host hint used by detected_git_remote_platforms(). Adding
    # a platform only requires a handler with this attribute — no logic-layer
    # literal (raw-20261212T045433Z §A).
    remote_host: str = ""
    # Registry-owned credential identity. Token env keys and the optional CLI
    # whose own login store may already hold a usable credential belong to the
    # platform handler, never to a logic-layer table that has to be kept in
    # sync by hand (raw-20261212T045433Z §A).
    credential_env_keys: tuple = ()
    credential_cli: str = ""
    # Capability flags: a logic-layer `if name == "<platform>"` branch is a
    # platform literal that silently mis-handles any new handler. Declare the
    # capability instead (raw-20261212T045433Z §A/A2 + §B).
    supports_discussions: bool = False
    pr_create_labels: bool = False

    @property
    @abstractmethod
    def name(self) -> str: ...
    @abstractmethod
    def detect(self) -> bool: ...
    def detect_repo(self) -> str: return ""
    @abstractmethod
    def create_issue(self, title: str, body: str, labels: str = "") -> dict: ...
    @abstractmethod
    def close_issue(self, issue_number: str) -> dict: ...
    def add_comment(self, issue_number: str, comment_body: str) -> dict:
        return {"status": "error", "error": "not implemented"}
    def update_issue(self, issue_number: str, title: str = "", body: str = "") -> dict:
        return {"status": "error", "error": "not implemented"}
    def add_label(self, issue_number: str, label: str) -> dict:
        """Optional: add a label to an EXISTING issue (raw-20261205T084654Z)."""
        return {"status": "error", "error": "not implemented"}
    def remove_label(self, issue_number: str, label: str) -> dict:
        """Optional: remove a label from an EXISTING issue."""
        return {"status": "error", "error": "not implemented"}
    def delete_issue(self, issue_number: str) -> dict:
        """Optional: not every platform can delete an issue (#4166)."""
        return {"status": "error", "error": "not implemented"}
    def delete_comment(self, issue_number: str, comment_id: str) -> dict:
        """Optional: single-comment deletion (#4740)."""
        return {"status": "error", "error": "not implemented"}
    def get_issue_state(self, issue_number: str) -> Optional[str]: return None
    def search_raw_issue(self, raw_key: str) -> Optional[dict]: return None
    def fetch_issue(self, issue_number: str) -> dict: return {}
    def fetch_pr(self, pr_number: str) -> dict:
        """Resolve one PR into a normalized dict (raw-20261211T055438Z).

        Returns at least: status, number, state, head_ref, head_sha,
        head_repo, head_clone_url, base_ref, base_repo, title, labels, body.
        The single platform API owner: callers must not shell out to gh/curl.
        """
        return {"status": "error", "error": "not implemented"}
    def create_pr(self, branch: str, base: str, title: str, body: str) -> dict:
        return {"status": "error", "error": "not implemented"}
    def ensure_pr(self, branch: str, base: str, title: str, body: str) -> dict:
        return self.create_pr(branch, base, title, body)
    def remote_name(self) -> str:
        try:
            remotes = run_text(
                ["git", "remote"], capture_output=True, text=True, check=True
            ).stdout.splitlines()
            fallback = ""
            for remote in remotes:
                url = run_text(
                    ["git", "remote", "get-url", remote], capture_output=True, text=True
                ).stdout.strip()
                if self.name in remote.lower() or self.name in url.lower():
                    return remote
                if not fallback and remote != "all":
                    fallback = remote
            return fallback if len([r for r in remotes if r != "all"]) == 1 else ""
        except Exception:
            return ""
    def fetch_branch_head(self, branch: str) -> Optional[str]:
        remote = self.remote_name()
        if not remote:
            return None
        ref = f"refs/remotes/{remote}/{branch}"

        def run_git(args: list[str], *, check: bool = False):
            try:
                return run_text(
                    args, capture_output=True, text=True,
                    timeout=GIT_FETCH_TIMEOUT_SECS, check=check,
                )
            except subprocess.TimeoutExpired as exc:
                # Normalise to an environment error that names the platform
                # and the remote, so the plan can show a real cause instead of
                # a bare "branch_state: error" (#4250).
                raise RuntimeError(
                    f"{self.name}: `{' '.join(args[:3])}` timed out after "
                    f"{GIT_FETCH_TIMEOUT_SECS}s (remote={remote}, branch={branch}); "
                    f"platform is unavailable"
                ) from exc

        fetched = run_git(["git", "fetch", remote, f"+refs/heads/{branch}:{ref}"])
        if fetched.returncode != 0:
            probe = run_git(["git", "ls-remote", "--heads", remote, branch])
            if probe.returncode == 0 and not probe.stdout.strip():
                return None
            raise RuntimeError((fetched.stderr or probe.stderr).strip()[:300])
        resolved = run_git(["git", "rev-parse", ref], check=True)
        return resolved.stdout.strip()
    def push_branch(self, branch: str) -> dict:
        remote = self.remote_name()
        if not remote:
            return {"status": "error", "error": f"no remote for {self.name}"}
        pushed = run_text(
            ["git", "push", remote, f"{branch}:refs/heads/{branch}"],
            capture_output=True,
            text=True,
        )
        if pushed.returncode != 0:
            return {"status": "error", "error": pushed.stderr.strip()[:300]}
        return {"status": "pushed", "remote": remote}
    def merge_pr(self, pr_number: str) -> dict:
        return {"status": "error", "error": "not implemented"}
    def close_pr(self, pr_number: str) -> dict:
        return {"status": "error", "error": "not implemented"}
    def get_assignees(self, issue_number: str) -> list[str]: return []
    def set_assignee(self, issue_number: str, login: str) -> tuple[bool, str]:
        return False, "not implemented"
    def list_open_issues(self) -> dict[str, str]: return {}
    def list_open_issue_records(self) -> dict[str, dict]: return {}
    def list_issue_comments(self, issue_number: str) -> list[dict]: return []
    def list_pr_reviews(self, pr_number: str) -> list[dict]: return []
    def list_pr_review_comments(self, pr_number: str) -> list[dict]: return []
    def list_ci_checks(self, pr_number: str) -> list[dict]: return []

# ══════════════════════════════════════════════
# Registry
# ══════════════════════════════════════════════

_registry: list[PlatformHandler] = []

def register(handler: PlatformHandler):
    _registry.append(handler)

# Successful probe results are cached for the life of the process: detection is a
# network read (e.g. `gh repo view`), and one PR flow asks for the same handler
# several times.  Failures are never cached so a later call can recover.
_HANDLER_PROBE_CACHE: dict[str, PlatformHandler] = {}

# Why the last probe of a platform failed. "not installed" / "not authenticated" /
# "timed out" / "no repo permission" are four different operator actions; folding
# them into one False is what made a missing `gh` binary look like an
# unsupported platform (#4149).
_HANDLER_PROBE_ERRORS: dict[str, str] = {}


def _probe_failure_reason(platform: str) -> str:
    return _HANDLER_PROBE_ERRORS.get(platform, "unavailable (probe did not run)")


def _probe_handler(platform: str) -> Optional[PlatformHandler]:
    cached = _HANDLER_PROBE_CACHE.get(platform)
    if cached is not None:
        return cached
    for handler in _registry:
        if handler.name != platform:
            continue
        reason = ""
        if hasattr(handler, "detect_reason"):
            probe = {"ok": False, "reason": ""}

            def _do_probe():
                ok_now, why = handler.detect_reason()
                probe["ok"], probe["reason"] = ok_now, why
                return True if ok_now else None

            value, _error = _retry_read(_do_probe)
            ok, reason = bool(value), probe["reason"]
        else:  # pragma: no cover - third-party handler without detect_reason
            value, _error = _retry_read(lambda: True if handler.detect() else None)
            ok = bool(value)
            if not ok:
                reason = "unavailable"
        if ok:
            _HANDLER_PROBE_CACHE[platform] = handler
            _HANDLER_PROBE_ERRORS.pop(platform, None)
            return handler
        _HANDLER_PROBE_ERRORS[platform] = reason or "unavailable"
        return None
    _HANDLER_PROBE_ERRORS[platform] = "not a registered platform"
    return None


def _handlers() -> list[PlatformHandler]:
    return [h for h in _registry if _probe_handler(h.name) is h]


def _primary_handlers() -> list[PlatformHandler]:
    """Available handlers ordered primary-first (§B3 read ordering)."""
    available = _handlers()
    order = _primary_first_order([h.name for h in available])
    by_name = {h.name: h for h in available}
    return [by_name[name] for name in order]


def _handler_for(platform: str) -> Optional[PlatformHandler]:
    """Resolve one handler from the *available* set, not the raw registry.

    Availability is `_handlers()`'s job (probe + cache). Walking `_registry`
    here instead made `_handler_for` bypass every injected handler list, so a
    caller that supplies its own handlers (tests, embedders) silently got real
    network clients — the write paths then reported live API errors instead of
    the injected results (raw-20261212T045433Z, adapter-write-roles harness).
    """
    for handler in _handlers():
        if handler.name == platform:
            return handler
    return None


def _ensure_handler(platform: str):
    """Resolve a handler for an execution step, failing closed with a receipt."""
    handler = _handler_for(platform)
    if handler is None:
        return None, {
            "status": "error",
            "stage": "execute",
            "error": f"platform handler unavailable: {platform} ({_probe_failure_reason(platform)})",
        }
    return handler, None

# ══════════════════════════════════════════════
# GitHub Handler
# ══════════════════════════════════════════════

def run_text(args, **kwargs):
    """Run a subprocess; force plain output for every ``gh`` JSON call.

    raw-20261208T105122Z: gh colour output is not JSON. Centralising the
    normalization here covers every current and future gh read path, so a
    new call site cannot silently reintroduce the "read failure = absence"
    misclassification.
    """
    if (args and isinstance(args[0], str)
            and os.path.basename(args[0]) == "gh"):
        kwargs["env"] = _plain_cli_env(kwargs.get("env"))
    return _run_text_raw(args, **kwargs)


def _plain_cli_env(base: dict | None = None) -> dict[str, str]:
    """Force machine-readable CLI output for JSON-parsing subprocess reads.

    raw-20261208T105122Z: FORCE_COLOR/CLICOLOR_FORCE make `gh --json` emit
    ANSI escapes, which json.loads rejects. The failure used to be swallowed
    as None ("transport unavailable"), i.e. a read failure was reported as
    an absence. Disabling colour at the subprocess boundary keeps the
    unknown/debt semantics intact for genuine transport failures.
    """
    env = dict(base or os.environ)
    env.update({
        "NO_COLOR": "1",
        "CLICOLOR": "0",
        "CLICOLOR_FORCE": "0",
        "GH_FORCE_TTY": "0",
    })
    return env


class GitHubHandler(PlatformHandler):
    name = "github"
    remote_host = "github.com"
    credential_env_keys = ("GITHUB_ACCESS_TOKEN", "GH_TOKEN", "GITHUB_TOKEN")
    credential_cli = "gh"
    supports_discussions = True

    def detect(self) -> bool:
        return self.detect_reason()[0]

    def detect_reason(self) -> tuple[bool, str]:
        """Probe `gh` and say WHY it is unusable, not just that it is."""
        try:
            r = run_text(["gh", "repo", "view", "--json", "nameWithOwner"],
                               capture_output=True, text=True, timeout=10)
        except FileNotFoundError:
            return False, "gh not installed (gh: command not found)"
        except subprocess.TimeoutExpired:
            return False, "gh timed out after 10s"
        except Exception as exc:
            return False, f"gh probe failed: {exc.__class__.__name__}"
        if r.returncode != 0:
            detail = ((r.stderr or "") + (r.stdout or "")).strip()
            line = detail.splitlines()[-1][:200] if detail else f"gh exited {r.returncode}"
            if re.search(r"auth|login|credential|token", line, re.IGNORECASE):
                return False, f"gh not authenticated ({line})"
            if re.search(r"timed? ?out|timeout", line, re.IGNORECASE):
                return False, f"gh timed out ({line})"
            if re.search(r"not found|could not resolve|permission|403|404", line, re.IGNORECASE):
                return False, f"gh has no access to the repository ({line})"
            # No gh binary: a token can still drive the GitHub write channel
            # through github_credential's REST downgrade. Keep fail-closed for
            # the no-credential case and emit the canonical BLOCKING hint.
            diagnosis = credentials_doctor("github")
            if diagnosis["ok"]:
                return True, f"token-only ({diagnosis['source']}); gh unavailable: {line}"
            return False, diagnosis["hint"]
        return True, ""

    def detect_repo(self) -> str:
        try:
            r = run_text(["gh", "repo", "view", "--json", "nameWithOwner",
                               "-q", ".nameWithOwner"], capture_output=True, text=True, timeout=10)
            return r.stdout.strip()
        except Exception:
            return ""

    def _repo(self) -> str:
        # #4166: shells that orchestrate a specific repo (issue-sync) pass it
        # explicitly; fixtures and worktrees without a matching remote fall
        # back to git detection.
        return (os.environ.get("FREELY_PLATFORM_REPO")
                or os.environ.get("GH_REPO")
                or self.detect_repo())


    def _gh_available(self) -> bool:
        return shutil.which("gh") is not None

    def _rest_read(self, method, path, params=None):
        """GitHub REST over HTTPS with a bearer token (no gh binary needed).

        raw-20261204T131307Z: credentials without gh used to make every GitHub
        read fail even when GITHUB_ACCESS_TOKEN was configured. A read failure
        returns None (unknown), never an empty result (fail-closed).
        """
        token = freely_env_value("GITHUB_ACCESS_TOKEN", "GH_TOKEN", "GITHUB_TOKEN")
        if not token:
            return None
        url = "https://api.github.com" + path
        data = None
        if method == "GET" and params:
            url += "?" + urllib.parse.urlencode(params)
        elif method != "GET":
            data = json.dumps(params or {}).encode("utf-8")
        req = urllib.request.Request(url, data=data, method=method, headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "freely",
        })
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                return json.loads(resp.read().decode("utf-8") or "{}")
        except Exception:
            return None

    @staticmethod
    def _label_names(labels: str) -> list[str]:
        return [name.strip() for name in labels.split(",") if name.strip()]

    def ensure_github_labels(self, labels: str) -> None:
        """Create labels that `gh issue create --label` refuses to add.

        GitHub does NOT auto-create labels, so a fresh repo (or a new label
        family such as severity/*) makes the entire issue create fail. This is
        called only after such a failure: the healthy path costs zero extra API
        calls, and an already-existing label simply returns a harmless error.
        """
        repo = self._repo()
        for name in self._label_names(labels):
            run_text(
                ["gh", "label", "create", name, "--repo", repo,
                 "--color", "0E8A16", "--description", "Freely issue label"],
                capture_output=True, text=True,
            )

    # ── credential discovery + channel downgrade (raw-20261202T130058Z) ──
    # Every write goes through github_credential.write: it probes every token
    # candidate (env -> credentials.env -> keyring) and falls back GraphQL ->
    # REST on permission/ambiguous failures. Receipts carry the actual source
    # and channel so callers never mistake a weak-token 403 for "no access".
    def _write(self, graphql_args, rest_method, rest_endpoint, rest_payload=None, before_rest=None):
        return github_credential.write(
            graphql_args, rest_method, rest_endpoint, rest_payload, before_rest,
        )

    def _rest_labels(self, labels: str, env: dict):
        """REST-only label bootstrap for the downgrade path."""
        repo = self._repo()
        for name in self._label_names(labels):
            run_text(
                ["gh", "api", "--method", "POST", f"repos/{repo}/labels",
                 "--input", "-"],
                input=json.dumps({"name": name, "color": "0E8A16",
                                  "description": "Freely issue label"}),
                capture_output=True, text=True, env=env,
            )

    def create_issue(self, title, body, labels=""):
        repo = self._repo()
        args = ["issue", "create", "--repo", repo, "--title", title, "--body", body]
        if labels:
            args += ["--label", labels]
        payload = {"title": title, "body": body}
        if labels:
            payload["labels"] = self._label_names(labels)
        before_rest = (lambda env: self._rest_labels(labels, env)) if labels else None
        out = self._write(args, "POST", f"repos/{repo}/issues", payload, before_rest)
        receipt = out.receipt
        if not out.ok:
            return {"status": "error", "error": github_credential.first_line(out.result), **receipt}
        if out.strategy == "rest":
            try:
                data = json.loads(out.result.stdout or "{}")
                return {"issue_id": str(data.get("number", "")), "url": data.get("html_url", ""),
                        "status": "created", **receipt}
            except json.JSONDecodeError:
                pass
        url = out.result.stdout.strip()
        return {"issue_id": url.split("/")[-1], "url": url, "status": "created", **receipt}

    def close_issue(self, issue_number, close_reason="", comment_body=""):
        repo = self._repo()
        args = ["issue", "close", "--repo", repo, issue_number]
        if close_reason:
            args += ["--reason", close_reason]
        out = self._write(args, "PATCH", f"repos/{repo}/issues/{issue_number}", {"state": "closed"})
        if not out.ok:
            return {"status": "error", "error": github_credential.first_line(out.result), **out.receipt}
        return {"status": "closed", **out.receipt}

    def add_comment(self, issue_number, comment_body):
        repo = self._repo()
        args = ["issue", "comment", "--repo", repo, issue_number, "--body", comment_body]
        out = self._write(args, "POST", f"repos/{repo}/issues/{issue_number}/comments",
                          {"body": comment_body})
        if not out.ok:
            return {"status": "error", "error": github_credential.first_line(out.result), **out.receipt}
        return {"status": "created", **out.receipt}

    def update_issue(self, issue_number, title="", body=""):
        repo = self._repo()
        args = ["issue", "edit", "--repo", repo, issue_number]
        payload = {}
        if title:
            args += ["--title", title]
            payload["title"] = title
        if body:
            args += ["--body", body]
            payload["body"] = body
        out = self._write(args, "PATCH", f"repos/{repo}/issues/{issue_number}", payload)
        if not out.ok:
            return {"status": "error", "error": github_credential.first_line(out.result), **out.receipt}
        return {"status": "updated", **out.receipt}

    def add_label(self, issue_number, label):
        repo = self._repo()
        # Ensure the label exists (GitHub refuses --add-label on unknown labels).
        try:
            self.ensure_github_labels(label)
        except Exception:
            pass
        out = self._write(
            ["issue", "edit", "--repo", repo, issue_number, "--add-label", label],
            "POST", f"repos/{repo}/issues/{issue_number}/labels", {"labels": [label]},
        )
        if not out.ok:
            return {"status": "error", "error": github_credential.first_line(out.result), **out.receipt}
        return {"status": "labelled", **out.receipt}

    def remove_label(self, issue_number, label):
        repo = self._repo()
        out = self._write(
            ["issue", "edit", "--repo", repo, issue_number, "--remove-label", label],
            "DELETE", f"repos/{repo}/issues/{issue_number}/labels/{label}",
        )
        if not out.ok:
            return {"status": "error", "error": github_credential.first_line(out.result), **out.receipt}
        return {"status": "unlabelled", **out.receipt}

    def delete_issue(self, issue_number):
        # #4166: issue-sync-bootstrap used to call `gh issue delete` itself,
        # which made it the only platform write outside this adapter.
        r = run_text(["gh", "issue", "delete", issue_number,
                            "--repo", self._repo(), "--yes"],
                           capture_output=True, text=True)
        return {"status": "deleted" if r.returncode == 0 else "error",
                "error": r.stderr[:200] if r.returncode != 0 else ""}

    def delete_comment(self, issue_number, comment_id):
        # #4740: the only GitHub comment write path stays inside the adapter.
        r = run_text(["gh", "api", f"repos/{self._repo()}/issues/comments/{comment_id}",
                            "-X", "DELETE"], capture_output=True, text=True)
        return {"status": "deleted" if r.returncode == 0 else "error",
                "error": r.stderr[:200] if r.returncode != 0 else ""}

    def get_issue_state(self, issue_number):
        try:
            r = run_text(["gh", "issue", "view", issue_number, "--repo", self._repo(),
                               "--json", "state", "--jq", ".state"],
                              capture_output=True, text=True, timeout=10)
            return r.stdout.strip() if r.returncode == 0 else None
        except Exception:
            return None

    def search_issues(self, keywords, state="open"):
        """Generic keyword search for B0 broad search (raw-20261208T063451Z).

        Returns the same unified shape as GiteeHandler.search_issues. A read
        failure is None (unknown), never an empty result (fail-closed).
        """
        repo = self._repo()
        if not repo:
            return None
        if not self._gh_available():
            payload = self._rest_read("GET", "/search/issues", {
                "q": f"{keywords} repo:{repo} is:issue is:{state}",
                "per_page": 30,
            })
            if not isinstance(payload, dict):
                return None
            payload = payload.get("items", [])
        else:
            try:
                r = run_text(
                    ["gh", "issue", "list", "--repo", repo, "--state", state,
                     "--search", str(keywords), "--limit", "30",
                     "--json", "number,title,url,state,labels",
                     "-q", "."],
                    capture_output=True, text=True, timeout=30,
                    env=_plain_cli_env(),
                )
                if r.returncode != 0 or not r.stdout.strip():
                    return None
                payload = json.loads(r.stdout)
            except Exception:
                return None
        if not isinstance(payload, list):
            return None
        results = []
        for issue in payload:
            if not isinstance(issue, dict):
                continue
            labels = issue.get("labels") or []
            label_names = [str(l.get("name", l)) for l in labels if isinstance(l, (dict, str))]
            results.append({
                "number": str(issue.get("number", "") or ""),
                "title": str(issue.get("title", "") or ""),
                "url": str(issue.get("url", "") or ""),
                "state": str(issue.get("state", "") or "").upper(),
                "repo": repo,
                "labels": label_names,
            })
        return results

    def search_raw_issue(self, raw_key):
        repo = self._repo()
        if not repo:
            return None
        try:
            matches = {}
            # #4743: query by title only and require the canonical identity
            # prefix. Body references are not replicas.
            result = run_text(
                ["gh", "issue", "list", "--repo", repo, "--state", "all",
                 "--search", f"raw-{raw_key} in:title", "--limit", "20",
                 "--json", "number,title,url"],
                capture_output=True, text=True, timeout=15,
                env=_plain_cli_env(),
            )
            # A transport failure is NOT an observation of absence. Fall back
            # to REST; only a confirmed REST result may be read as presence or
            # absence. Returning {"matches": []} here used to be read as
            # "verified missing" by _discover_one, which made guarded PRs fail
            # on a TLS blip (raw-20261207T055200Z).
            if result.returncode != 0:
                return self._search_raw_issue_via_rest(raw_key, repo)
            if result.stdout.strip():
                for issue in json.loads(result.stdout):
                    if not is_identity_title(issue.get("title", ""), raw_key):
                        continue
                    issue_id = str(issue.get("number", "") or "")
                    if issue_id:
                        matches[issue_id] = {
                            "issue_number": issue_id,
                            "title": issue.get("title", ""),
                            "url": issue.get("url", ""),
                        }
            candidates = list(matches.values())
            if len(candidates) == 1:
                return {**candidates[0], "matches": candidates}
            return {"matches": candidates}
        except Exception:
            return None

    def _search_raw_issue_via_rest(self, raw_key, repo):
        """REST fallback for raw-key title search (GraphQL is unreliable)."""
        query = f"raw-{raw_key} in:title repo:{repo}"
        if not self._gh_available():
            # raw-20261204T131307Z: no gh binary -> drive REST directly.
            payload = self._rest_read("GET", "/search/issues",
                                      {"q": query, "per_page": 100})
            if not isinstance(payload, dict):
                return None  # unreadable -> unknown, never absence
            page_list = [payload]
        else:
            try:
                r = run_text(
                    ["gh", "api", "--paginate", "--slurp",
                     f"search/issues?q={urllib.parse.quote(query)}&per_page=100"],
                    capture_output=True, text=True, timeout=30,
                    env=_plain_cli_env(),
                )
                if r.returncode != 0 or not r.stdout.strip():
                    return None
                pages = json.loads(r.stdout)
            except Exception:
                return None
            page_list = pages if isinstance(pages, list) else [pages]
        matches = {}
        for page in page_list:
            items = page.get("items", []) if isinstance(page, dict) else page
            if not isinstance(items, list):
                continue
            for issue in items:
                if not isinstance(issue, dict):
                    continue
                if not is_identity_title(issue.get("title", ""), raw_key):
                    continue
                number = str(issue.get("number", "") or "")
                if number:
                    matches[number] = {
                        "issue_number": number,
                        "title": issue.get("title", ""),
                        "url": issue.get("html_url", ""),
                    }
        candidates = list(matches.values())
        if len(candidates) == 1:
            return {**candidates[0], "matches": candidates}
        return {"matches": candidates}

    def fetch_issue(self, issue_number):
        try:
            r = run_text(["gh", "issue", "view", issue_number, "--repo", self._repo(),
                               "--json", "title,body,createdAt,updatedAt,labels,state,comments"],
                              capture_output=True, text=True, timeout=15,
                              env=_plain_cli_env())
            if r.returncode == 0 and r.stdout.strip():
                data = json.loads(r.stdout)
                return {"title": data.get("title", ""), "body": data.get("body", ""),
                        "created_at": data.get("createdAt", ""), "updated_at": data.get("updatedAt", ""),
                        "labels": [l["name"] for l in data.get("labels", [])],
                        "comments": [c.get("body", "") for c in data.get("comments", [])],
                        "state": data.get("state", "").upper()}
        except Exception:
            pass
        return {}

    def create_pr(self, branch, base, title, body, labels=""):
        # GitHub REST create-pull has no `labels` field; labels (e.g. the doing
        # claim) must be added afterwards via add_label. `labels` is accepted
        # only for a uniform handler signature (raw-20261208T073734Z).
        repo = self._repo()
        cmd = ["pr", "create", "--repo", repo, "--head", branch, "--base", base]
        if title: cmd.extend(["--title", title])
        if body: cmd.extend(["--body", body])
        out = self._write(cmd, "POST", f"repos/{repo}/pulls",
                          {"head": branch, "base": base, "title": title, "body": body})
        if not out.ok:
            return {"status": "error", "error": github_credential.first_line(out.result), **out.receipt}
        if out.strategy == "rest":
            try:
                data = json.loads(out.result.stdout or "{}")
                return {"url": data.get("html_url", ""), "number": str(data.get("number", "")),
                        "status": "created", **out.receipt}
            except json.JSONDecodeError:
                pass
        url = out.result.stdout.strip()
        return {"url": url, "number": url.split("/")[-1] if url else "",
                "status": "created", **out.receipt}

    def fetch_pr(self, pr_number):
        """Resolve one GitHub PR without bypassing this adapter (raw-20261211T055438Z)."""
        out = run_text(
            ["gh", "api", f"repos/{self._repo()}/pulls/{pr_number}"],
            capture_output=True, text=True, env=_plain_cli_env())
        if out.returncode != 0:
            return {"status": "error", "error": (out.stderr or "").strip()[:200]}
        try:
            d = json.loads(out.stdout or "{}")
        except json.JSONDecodeError as exc:
            return {"status": "error", "error": f"invalid GitHub PR response: {exc}"}
        head = d.get("head") or {}
        base = d.get("base") or {}
        hrepo = head.get("repo") or {}
        brepo = base.get("repo") or {}
        return {
            "status": "ok", "number": str(d.get("number", pr_number)),
            "state": d.get("state", "") or "",
            "head_ref": head.get("ref", "") or "",
            "head_sha": head.get("sha", "") or "",
            "head_repo": hrepo.get("full_name", "") or "",
            "head_clone_url": hrepo.get("clone_url", "") or "",
            "head_fork": bool(hrepo.get("fork", False)),
            "base_ref": base.get("ref", "") or "",
            "base_repo": brepo.get("full_name", "") or "",
            "title": d.get("title", "") or "",
            "labels": [str(x.get("name", "")) for x in (d.get("labels") or [])
                       if x.get("name")],
            "body": d.get("body", "") or "",
        }

    def pr_labels(self, pr_number):
        """Labels on an existing PR, or None when unreadable (debt, not fact)."""
        try:
            out = run_text(
                ["gh", "pr", "view", pr_number, "--repo", self._repo(),
                 "--json", "labels"], capture_output=True, text=True,
                env=_plain_cli_env())
            if out.returncode != 0:
                return None
            data = json.loads(out.stdout.strip() or "{}")
            return [str(l.get("name", "")) for l in (data.get("labels") or []) if l.get("name")]
        except Exception:
            return None

    def ensure_pr(self, branch, base, title, body):
        listed = run_text(
            ["gh", "pr", "list", "--repo", self._repo(), "--head", branch,
             "--base", base, "--state", "open", "--json", "number,url,title,body"],
            capture_output=True, text=True, env=_plain_cli_env(),
        )
        if listed.returncode != 0:
            return {"status": "error", "error": listed.stderr.strip()[:200]}
        try:
            matches = json.loads(listed.stdout or "[]")
        except json.JSONDecodeError as exc:
            return {"status": "error", "error": f"invalid GitHub PR response: {exc}"}
        if not matches:
            return self.create_pr(branch, base, title, body)
        existing = matches[0]
        number = str(existing.get("number", ""))
        changed = existing.get("title", "") != title or existing.get("body", "") != body
        if changed:
            edited = self._write(
                ["pr", "edit", number, "--repo", self._repo(), "--title", title, "--body", body],
                "PATCH", f"repos/{self._repo()}/pulls/{number}",
                {"title": title, "body": body},
            )
            if not edited.ok:
                return {"status": "error", "error": github_credential.first_line(edited.result),
                        **edited.receipt}
        return {
            "status": "updated" if changed else "reused",
            "number": number,
            "url": existing.get("url", ""),
        }

    def merge_pr(self, pr_number):
        repo = self._repo()
        out = self._write(
            ["pr", "merge", pr_number, "--repo", repo, "--squash", "--delete-branch"],
            "PUT", f"repos/{repo}/pulls/{pr_number}/merge", {"merge_method": "squash"},
        )
        if not out.ok:
            return {"status": "error", "error": github_credential.first_line(out.result), **out.receipt}
        return {"status": "merged", "platform": self.name, "number": pr_number, **out.receipt}

    def close_pr(self, pr_number):
        repo = self._repo()
        out = self._write(
            ["pr", "close", pr_number, "--repo", repo],
            "PATCH", f"repos/{repo}/pulls/{pr_number}", {"state": "closed"},
        )
        if not out.ok:
            return {"status": "error", "error": github_credential.first_line(out.result), **out.receipt}
        return {"status": "closed", "platform": self.name, "number": pr_number, **out.receipt}

    def get_assignees(self, issue_number):
        try:
            r = run_text(["gh", "issue", "view", issue_number, "--repo", self._repo(),
                               "--json", "assignees", "--jq", ".[].login"],
                              capture_output=True, text=True)
            if r.returncode != 0:
                return []
            return [line.strip() for line in r.stdout.splitlines() if line.strip()]
        except Exception:
            return []

    def set_assignee(self, issue_number, login):
        try:
            run_text(["gh", "api", "--method", "POST",
                           f"repos/{self._repo()}/issues/{issue_number}/assignees", "--input", "-"],
                          input=f'{{"assignees":["{login}"]}}', text=True, check=True, capture_output=True)
            return True, f"Assigned {login} to GitHub #{issue_number}"
        except Exception as e:
            return False, f"Failed to assign on GitHub: {e}"

    def _open_issue_records_via_rest(self):
        """Open issues via the REST endpoint.

        `gh issue list --json` goes through GraphQL, which intermittently
        answers 504.  REST is independent and stays available, so it is the
        fallback instead of returning {} (which callers read as "no open
        issues" and misdiagnose platform parity/scan).
        """
        repo = self._repo()
        if not repo:
            self.read_health = {"ok": False, "error": "REST fallback: repo unresolved", "partial": True}
            return {}
        try:
            r = run_text(["gh", "api", "--paginate", "--slurp",
                                f"repos/{repo}/issues?state=open&per_page=100"],
                               capture_output=True, text=True, timeout=30)
            if r.returncode != 0 or not r.stdout.strip():
                self.read_health = {"ok": False, "partial": True,
                                    "error": f"REST fallback failed: {(r.stderr or 'empty response')[:200]}"}
                return {}
            pages = json.loads(r.stdout)
        except Exception as exc:
            self.read_health = {"ok": False, "partial": True,
                                "error": f"REST fallback failed: {str(exc)[:200]}"}
            return {}
        # A valid (possibly empty) REST response means the read succeeded.
        self.read_health = {"ok": True, "error": "", "partial": False}
        records = {}
        page_list = pages if isinstance(pages, list) else [pages]
        for page in page_list:
            if not isinstance(page, list):
                continue
            for issue in page:
                if "pull_request" in issue:
                    continue
                number = str(issue.get("number", ""))
                if not number:
                    continue
                records[number] = open_issue_record(self.name, issue)
        return records

    def list_open_issues(self):
        records = self.list_open_issue_records()
        return {number: record.get("state", "OPEN") for number, record in records.items()}

    def list_open_issue_records(self):
        self.read_health = {"ok": True, "error": "", "partial": False}
        repo = self._repo()
        if not repo:
            self.read_health = {"ok": False, "error": "github repo unresolved", "partial": True}
            return {}
        errors: list[str] = []
        for attempt in range(2):
            try:
                r = run_text(["gh", "issue", "list", "--repo", repo, "--state", "open", "--limit", "1000",
                                    "--json", "number,title,body,state,labels"], capture_output=True, text=True, timeout=30)
                if r.returncode == 0 and r.stdout.strip():
                    self.read_health = {"ok": True, "error": "", "partial": False}
                    return {str(issue["number"]): open_issue_record(self.name, issue)
                            for issue in json.loads(r.stdout or "[]")}
                errors.append((r.stderr or "empty response")[:180])
            except Exception as exc:
                errors.append(str(exc)[:180])
            if attempt == 0:
                time.sleep(0.3)
        # GraphQL failed twice; the REST fallback is preserved (never removed).
        fallback = self._open_issue_records_via_rest()
        if not self.read_health.get("ok"):
            self.read_health = {"ok": False, "partial": True,
                                "error": ("GraphQL: " + "; ".join(errors) + " | REST: "
                                          + str(self.read_health.get("error", "")))[:400]}
        return fallback

    def _gh_json(self, args: list[str], timeout: int = 30):
        repo = self._repo()
        if not repo:
            return None
        r = run_text(["gh", *args, "--repo", repo], capture_output=True, text=True, timeout=timeout)
        if r.returncode != 0 or not r.stdout.strip():
            return None
        try:
            return json.loads(r.stdout)
        except Exception:
            return None

    def list_issue_comments(self, issue_number: str) -> list[dict]:
        # raw-20261211T080409Z: gh `issue view --json comments` returns GraphQL
        # node IDs (IC_kw...), but `delete_comment` (REST issues/comments/{id})
        # and the module-level comment-delete contract require a NUMERIC id.
        # Read via the REST list endpoint so the id we hand to the caller is
        # directly usable by comment-delete; no implicit id translation later.
        repo = self._repo()
        if not repo:
            return []
        try:
            r = run_text(
                ["gh", "api", f"repos/{repo}/issues/{issue_number}/comments", "--paginate"],
                capture_output=True, text=True, timeout=30,
            )
        except Exception:
            return []
        if r.returncode != 0 or not r.stdout.strip():
            return []
        try:
            rows = json.loads(r.stdout)
        except Exception:
            return []
        return [
            {"id": str(c.get("id", "")), "author": c.get("user") or {},
             "association": c.get("author_association", ""),
             "body": c.get("body", ""), "created_at": c.get("created_at", "")}
            for c in (rows or []) if str(c.get("id", "")).isdigit()
        ]

    def list_pr_reviews(self, pr_number: str) -> list[dict]:
        data = self._gh_json(["pr", "view", str(pr_number), "--json", "reviews"])
        out = []
        for r in (data or {}).get("reviews", []) or []:
            out.append({"id": r.get("id"), "author": r.get("author") or {},
                        "state": r.get("state", ""), "body": r.get("body", ""),
                        "submitted_at": r.get("submittedAt", ""), "commit": r.get("commit", {})})
        return out

    def list_pr_review_comments(self, pr_number: str) -> list[dict]:
        repo = self._repo()
        if not repo:
            return []
        r = run_text(["gh", "api", f"repos/{repo}/pulls/{pr_number}/comments", "--paginate"],
                           capture_output=True, text=True, timeout=30)
        if r.returncode != 0 or not r.stdout.strip():
            return []
        try:
            rows = json.loads(r.stdout)
        except Exception:
            return []
        return [{"id": c.get("id"), "author": c.get("user") or {}, "body": c.get("body", ""),
                 "path": c.get("path", ""), "line": c.get("line"), "created_at": c.get("created_at", "")}
                for c in rows or []]

    def list_ci_checks(self, pr_number: str) -> list[dict]:
        data = self._gh_json(["pr", "checks", str(pr_number), "--json", "name,state,bucket,link"])
        out = []
        for c in data or []:
            link = c.get("link", "")
            cid = link.rstrip("/").split("/")[-1] if link else c.get("name", "")
            out.append({"id": cid, "name": c.get("name", ""), "state": c.get("state", ""),
                        "conclusion": c.get("state", ""), "link": link})
        return out

    # ── CI check-runs for a commit (raw-20261212T045433Z §D) ──
    def list_check_runs(self, head_sha: str) -> Optional[list[dict]]:
        """Check-runs attached to ``head_sha``. ``None`` = read failure (unknown).

        Kept separate from ``list_ci_checks``: that one is PR-scoped and answers
        "did this PR pass", this one answers "what is on this commit right now",
        which is what a bounded wait has to poll.
        """
        repo = self._repo()
        if not repo or not head_sha:
            return None
        try:
            r = run_text(["gh", "api", f"repos/{repo}/commits/{head_sha}/check-runs",
                          "--jq", ".check_runs"],
                         capture_output=True, text=True, timeout=30)
        except Exception:
            return None
        if r.returncode != 0 or not r.stdout.strip():
            return None
        try:
            payload = json.loads(r.stdout)
        except Exception:
            return None
        if not isinstance(payload, list):
            return None
        return [{"id": str(c.get("id", "")),
                 "name": str(c.get("name", "")),
                 "status": str(c.get("status", "")),
                 "conclusion": str(c.get("conclusion") or ""),
                 "link": str(c.get("html_url") or "")}
                for c in payload if isinstance(c, dict)]

    def complete_check_run(self, check_run_id: str, title: str, summary: str) -> dict:
        """Flip an EXISTING check-run to success. NEVER creates one.

        Self-issuing the acceptance stamp is the bypass this method must not
        reintroduce: the only mutation is a PATCH of an id the caller read from
        the platform, and the caller (pr-merge-guarded) is required to have
        found a CI-created check first.
        """
        repo = self._repo()
        if not repo or not check_run_id:
            return {"status": "error", "error": "missing repo or check-run id"}
        try:
            r = run_text(["gh", "api", "-X", "PATCH",
                          f"repos/{repo}/check-runs/{check_run_id}",
                          "--field", "status=completed",
                          "--field", "conclusion=success",
                          "--field", f"output[title]={title}",
                          "--field", f"output[summary]={summary}"],
                         capture_output=True, text=True, timeout=30)
        except Exception as exc:
            return {"status": "error", "error": str(exc)[:200]}
        if r.returncode != 0:
            return {"status": "error",
                    "error": ((r.stderr or "") + (r.stdout or "")).strip()[:200]}
        return {"status": "completed", "id": str(check_run_id)}

# ══════════════════════════════════════════════
# Gitee Handler
# ══════════════════════════════════════════════

class GiteeHandler(PlatformHandler):
    name = "gitee"
    remote_host = "gitee.com"
    credential_env_keys = ("GITEE_ACCESS_TOKEN", "GITEE_TOKEN")
    pr_create_labels = True

    def detect(self) -> bool:
        return self.detect_reason()[0]

    def detect_reason(self) -> tuple[bool, str]:
        diagnosis = credentials_doctor("gitee")
        if not diagnosis["ok"]:
            return False, diagnosis["hint"]
        repo = self.detect_repo()
        if not repo:
            return False, "gitee repo not detectable from git remotes"
        return True, ""

    def detect_repo(self) -> str:
        try:
            r = run_text(["git", "remote", "-v"], capture_output=True, text=True)
            for line in r.stdout.splitlines():
                m = re.search(r"gitee[^:/]*[:/]([^/\s]+/[^/\s]+)", line)
                if m: return m.group(1).replace('.git', '')
        except Exception:
            pass
        return ""

    def _repo(self) -> str:
        # #4166: shells that orchestrate a specific repo (issue-sync) pass it
        # explicitly; fixtures and worktrees without a matching remote fall
        # back to git detection.
        return os.environ.get("FREELY_PLATFORM_REPO") or self.detect_repo()

    def _run(self, *args, timeout=None):
        kwargs = {"capture_output": True, "text": True}
        if timeout is not None:
            kwargs["timeout"] = timeout
        return run_text([sys.executable, str(_RUNTIME_DIR / "gitee-issue.py"),
                               "--repo", self._repo(), *args], **kwargs)

    def create_issue(self, title, body, labels=""):
        args = ["create", "--title", title, "--body", body]
        if labels:
            args += ["--labels", labels]
        r = self._run(*args)
        if r.returncode != 0: return {"status": "error", "error": r.stderr.strip()[:200]}
        m = re.search(r'"number"\s*:\s*"?([^"\s,]+)"?', r.stdout.strip())
        return {"issue_id": m.group(1) if m else "?", "status": "created"}

    def close_issue(self, issue_number, close_reason="", comment_body=""):
        args = ["close", issue_number]
        if comment_body:
            args += ["--comment", comment_body]
        r = self._run(*args)
        if r.returncode == 0:
            return {"status": "closed"}
        # raw-20261212T054514Z: never drop the raw CLI error (HTTP 404 etc).
        # gitee 404 is ambiguous (absent vs already closed) -> give an
        # executable all-states probe so the operator can tell which.
        raw_error = (r.stderr or r.stdout or "").strip()[:200]
        result = {"status": "error", "error": raw_error or "gitee close failed"}
        result["guidance"] = gitee_close_guidance(str(issue_number), raw_error)
        return result

    def add_comment(self, issue_number, comment_body):
        r = self._run("comment", issue_number, "--body", comment_body)
        return {"status": "created" if r.returncode == 0 else "error"}

    def delete_comment(self, issue_number, comment_id):
        r = self._run("delete-comment", str(comment_id))
        return {"status": "deleted" if r.returncode == 0 else "error",
                "error": r.stderr[:200] if r.returncode != 0 else ""}

    def update_issue(self, issue_number, title="", body=""):
        args = ["update", issue_number]
        if title: args += ["--title", title]
        if body: args += ["--body", body]
        r = self._run(*args)
        return {"status": "updated" if r.returncode == 0 else "error"}

    def add_label(self, issue_number, label):
        """Atomic POST /issues/{n}/labels (raw-20261208T061941Z).

        The former read-then-full-update lost concurrent label changes (doing
        claim/release and issue-sync backfill). A single atomic write removes
        the race; adding an already-present label is idempotent on Gitee.
        """
        r = self._run("label", "add", str(issue_number), "--labels", label)
        if r.returncode != 0:
            return {"status": "error", "error": r.stderr.strip()[:200]}
        return {"status": "labelled"}

    def remove_label(self, issue_number, label):
        """Atomic DELETE /issues/{n}/labels/{name} (raw-20261208T061941Z).

        raw-20261210T050149Z: Gitee returns 404 `Labels not found` when the
        label is already absent. That means "already released", not failure.
        """
        r = self._run("label", "remove", str(issue_number), "--labels", label)
        if r.returncode != 0:
            err = r.stderr.strip()[:200]
            low = err.lower()
            if "404" in err or "labels not found" in low:
                return {"status": "unlabelled", "already_absent": True}
            return {"status": "error", "error": err}
        return {"status": "unlabelled"}

    def get_issue_state(self, issue_number):
        try:
            r = self._run("get", issue_number)
            if r.returncode == 0 and r.stdout.strip():
                return str(json.loads(r.stdout).get("state", "")).lower()
        except Exception:
            pass
        return None

    def search_issues(self, keywords, state="open"):
        """Server-side keyword search via `gitee-issue.py search`.

        Returns normalized entries ``{number, title, url, state, repo}`` aligned
        with the GitHub handler.  A read failure/timeout returns None so the
        caller can report `unknown` instead of a false "no hit" (fail-closed).
        No pagination loop: the endpoint narrows server-side in a single read.
        """
        repo = self._repo()
        if not repo:
            return None
        # raw-20261208T105122Z: Gitee v5 rejects state="all" with HTTP 400.
        # An empty state is a single plain read covering open AND closed
        # (verified against IL1A4W closed / IL1AFO open), preserving the
        # "one server-side read" contract instead of two paged queries.
        if state == "all":
            state = ""
        r = self._run("search", "--q", keywords, "--state", state)
        if r.returncode != 0 or not r.stdout.strip():
            # raw-20261211T141602Z: a repo-scoped Gitee token has no
            # /search/issues permission (HTTP 403) but list/get/create work.
            # Fall back to the available paginated `list` read and filter
            # locally by keywords. This is NOT silent degradation: the
            # fallback is announced and only triggers on an explicit 403,
            # never on a generic transport failure (which stays None =
            # unknown, per raw-20261207T055200Z).
            out = (r.stdout or "") + (r.stderr or "")
            if r.returncode != 0 and ("403" in out or "无权" in out or "permission" in out.lower()):
                print(f"[gitee-search] 403 on /search/issues; falling back to "
                      f"paginated list for keywords={keywords!r} (raw-20261211T141602Z)",
                      file=sys.stderr)
                return self._search_issues_via_list(keywords, state)
            return None
        try:
            payload = json.loads(r.stdout)
        except Exception:
            return None
        if not isinstance(payload, list):
            return None
        results = []
        for issue in payload:
            if not isinstance(issue, dict):
                continue
            number = str(issue.get("number", issue.get("id", "")) or "")
            item_repo = issue.get("repo") or issue.get("repository") or repo
            if isinstance(item_repo, dict):
                item_repo = item_repo.get("full_name", "")
            results.append({
                "number": number,
                "title": str(issue.get("title", "") or ""),
                "url": str(issue.get("html_url", issue.get("url", "")) or ""),
                "state": str(issue.get("state", "") or "").upper(),
                "repo": str(item_repo),
            })
        return results

    def _search_issues_via_list(self, keywords, state="open"):
        """raw-20261211T141602Z: filter the available `list` read locally.

        Used only when /search/issues is denied (403). Keeps the same
        normalized entry shape as search_issues so callers (search_raw_issue,
        discover_raw_replicas) are unchanged.

        raw-20261211T141947Z: use the CORRECT Gitee list contract — a single
        `list --state ''` read covers open+closed (Gitee v5; --state '' is not
        the illegal --state all). Stop paging as soon as the identity match is
        found instead of enumerating all 20 pages (that was the #4976-style
        stall this fallback was meant to avoid). A read failure returns None
        (unknown, never a false "no hit").
        """
        repo = self._repo()
        if not repo:
            return None
        needle = str(keywords or "").lower()
        if not needle:
            return None
        results = []
        seen = set()
        # One read covers open+closed; --state all is rejected by Gitee v5.
        for page in range(1, 21):
            try:
                r = self._run("list", "--state", "", "--per-page", "100",
                              "--page", str(page))
            except Exception:
                return None
            if r.returncode != 0 or not r.stdout.strip():
                # A non-last empty page is a read failure (unknown), not absence.
                return None
            try:
                batch = json.loads(r.stdout)
            except Exception:
                return None
            if not isinstance(batch, list):
                return None
            if not batch:
                break
            exhausted = len(batch) < 100
            for issue in batch:
                if not isinstance(issue, dict):
                    continue
                number = str(issue.get("number", issue.get("id", "")) or "")
                if not number or number in seen:
                    continue
                title = str(issue.get("title", "") or "")
                # raw-20261211T141947Z: match ONLY the identity title prefix
                # [RAW-{key}]. Body keyword matching wrongly returned issues
                # that merely *mention* the key in their description (the
                # #4743 contract: body references are not replicas).
                if not _identity_key_matches_title(title, needle):
                    continue
                seen.add(number)
                item_repo = issue.get("repo") or issue.get("repository") or repo
                if isinstance(item_repo, dict):
                    item_repo = item_repo.get("full_name", "")
                results.append({
                    "number": number,
                    "title": title,
                    "url": str(issue.get("html_url", issue.get("url", "")) or ""),
                    "state": str(issue.get("state", "") or "").upper(),
                    "repo": str(item_repo),
                })
            # Found the identity match — stop paging (no full enumeration).
            if results and not exhausted:
                break
            if exhausted:
                break
        return results

    def search_raw_issue(self, raw_key):
        # raw-20261208T060346Z: server-side keyword search replaces the former
        # 20-page full enumeration (#4976 root cause).
        # raw-20261211T141947Z: a single state-less read covers open+closed.
        # Gitee v5 /search/issues with repository-scoped tokens returns 403
        # regardless of state; search_issues then falls back to ONE
        # `list --state ''` read (all states). Do NOT split into open+closed —
        # that doubled the fallback cost. A read failure stays None (unknown).
        batch = self.search_issues(f"raw-{raw_key}", state="")
        if batch is None:
            return None  # read failure != confirmed no-hit
        issues = batch
        matches = {}
        for issue in issues:
            title = issue.get("title", "")
            if not is_identity_title(title, raw_key):
                continue
            issue_id = issue.get("number", "")
            if issue_id:
                matches[issue_id] = {
                    "issue_number": issue_id,
                    "title": title,
                    "url": issue.get("url", ""),
                }
        candidates = list(matches.values())
        if len(candidates) == 1:
            return {**candidates[0], "matches": candidates}
        return {"matches": candidates}

    def fetch_issue(self, issue_number):
        r = self._run("get", issue_number)
        if r.returncode == 0 and r.stdout.strip():
            try:
                data = json.loads(r.stdout)
                comments = data.get("comments", [])
                comments = comments if isinstance(comments, list) else []
                return {"title": data.get("title", ""), "body": data.get("body", ""),
                        "created_at": data.get("created_at", ""), "updated_at": data.get("updated_at", ""),
                        "labels": [l.get("name", "") for l in data.get("labels", [])],
                        "comments": [c.get("body", "") for c in comments],
                        "state": data.get("state", "").upper()}
            except Exception: pass
        return {}

    def _api(self, method, path, payload=None, timeout=None):
        """PR-only transport, unified with gitee-issue.py:api_request policy.

        Token goes in the Bearer header (never the URL) and the timeout comes
        from the shared `request_timeout_secs()` unless a caller passes an
        explicit short timeout for an enumeration read.
        """
        token = freely_env_value("GITEE_ACCESS_TOKEN", "GITEE_TOKEN")
        url = f"https://gitee.com/api/v5/repos/{self._repo()}{path}"
        values = dict(payload or {})
        data = None
        headers = {"Accept": "application/json"}
        if token:
            headers["Authorization"] = f"Bearer {token}"
        if method == "GET":
            if values:
                url = f"{url}?{urllib.parse.urlencode(values, doseq=True)}"
        else:
            data = urllib.parse.urlencode(values, doseq=True).encode("utf-8")
            headers["Content-Type"] = "application/x-www-form-urlencoded"
        request = urllib.request.Request(url, data=data, headers=headers, method=method)
        effective_timeout = timeout if timeout is not None else gitee_runtime().request_timeout_secs()
        try:
            with urllib.request.urlopen(request, timeout=effective_timeout) as response:
                return response.status, json.loads(response.read().decode("utf-8") or "{}")
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")[:300]
            raise RuntimeError(f"Gitee API {exc.code}: {detail}") from exc

    def create_pr(self, branch, base, title, body, labels=""):
        try:
            payload = {"head": branch, "base": base, "title": title, "body": body}
            if labels:
                payload["labels"] = labels
            _, result = self._api("POST", "/pulls", payload)
            return {
                "status": "created",
                "number": str(result.get("number", "")),
                "url": result.get("html_url", ""),
            }
        except Exception as exc:
            return {"status": "error", "error": str(exc)[:300]}

    def fetch_pr(self, pr_number):
        """Resolve one Gitee PR without bypassing this adapter (raw-20261211T055438Z)."""
        try:
            _, d = self._api("GET", f"/pulls/{pr_number}")
        except Exception as exc:
            return {"status": "error", "error": str(exc)[:300]}
        head = d.get("head") or {}
        base = d.get("base") or {}
        hrepo = head.get("repo") or {}
        if isinstance(hrepo, str):
            hrepo = {"full_name": hrepo}
        brepo = base.get("repo") or {}
        if isinstance(brepo, str):
            brepo = {"full_name": brepo}
        huser = head.get("user") or {}
        base_owner = self._repo().split("/", 1)[0]
        head_owner = huser.get("login", "") or hrepo.get("owner", "") or ""
        head_full = hrepo.get("full_name", "") or head_owner
        labels = d.get("labels") or []
        return {
            "status": "ok", "number": str(d.get("number", pr_number)),
            "state": d.get("state", "") or "",
            "head_ref": head.get("ref", "") or "",
            "head_sha": head.get("sha", "") or "",
            "head_repo": head_full,
            "head_clone_url": hrepo.get("clone_url", "") or "",
            "head_fork": bool(head_full and base_owner and head_full.split("/", 1)[0] != base_owner),
            "base_ref": base.get("ref", "") or "",
            "base_repo": brepo.get("full_name", "") or "",
            "title": d.get("title", "") or "",
            "labels": [str(x.get("name", "")) for x in labels
                       if isinstance(x, dict) and x.get("name")],
            "body": d.get("body", "") or "",
        }

    def pr_labels(self, pr_number):
        """Labels on an existing PR, or None when unreadable (debt, not fact)."""
        try:
            _, result = self._api("GET", f"/pulls/{pr_number}")
            return [str(l.get("name", "")) for l in (result.get("labels") or []) if l.get("name")]
        except Exception:
            return None

    def ensure_pr(self, branch, base, title, body):
        try:
            # Bounded, configurable enumeration. A read failure is an error
            # (never a silent create that would duplicate an existing PR).
            _, pulls = self._api(
                "GET", "/pulls", {"state": "open", "per_page": "100"},
                timeout=gitee_enum_timeout_secs(),
            )
            owner = self._repo().split("/", 1)[0]
            matches = [
                pull for pull in pulls
                if pull.get("base", {}).get("ref") == base
                and pull.get("head", {}).get("ref") == branch
                and pull.get("head", {}).get("user", {}).get("login", owner) == owner
            ]
            if not matches:
                return self.create_pr(branch, base, title, body)
            existing = matches[0]
            number = str(existing.get("number", ""))
            changed = existing.get("title", "") != title or existing.get("body", "") != body
            if changed:
                self._api("PATCH", f"/pulls/{number}", {"title": title, "body": body})
            return {
                "status": "updated" if changed else "reused",
                "number": number,
                "url": existing.get("html_url", ""),
            }
        except Exception as exc:
            return {"status": "error", "error": str(exc)[:300]}

    def merge_pr(self, pr_number):
        # raw-20261211T141830Z: gitee PR merge via v5 API (was silent skipped).
        # GiteeHandler has NO _write (that's GitHubHandler) — use _api, the
        # unified PR-only transport (token in Bearer header, not URL).
        # REALLY verified: PUT /repos/{o}/{r}/pulls/{n}/merge with repo-scoped
        # token returns 404 "Pull Request not found" on an unknown PR, not 403.
        try:
            status, result = self._api(
                "PUT", f"/pulls/{pr_number}/merge", {"merge_method": "squash"})
            return {"status": "merged", "platform": self.name,
                    "number": str(pr_number), "http_status": status,
                    "result": result}
        except Exception as exc:
            return {"status": "error", "error": str(exc)[:300]}

    def close_pr(self, pr_number):
        # raw-20261211T141830Z: gitee PR close via v5 API (was silent skipped).
        # Gitee v5 PATCH /repos/{o}/{r}/pulls/{n} {"state":"closed"} via _api.
        try:
            status, result = self._api(
                "PATCH", f"/pulls/{pr_number}", {"state": "closed"})
            return {"status": "closed", "platform": self.name,
                    "number": str(pr_number), "http_status": status,
                    "result": result}
        except Exception as exc:
            return {"status": "error", "error": str(exc)[:300]}

    def get_assignees(self, issue_number):
        try:
            r = self._run("get", str(issue_number))
            if r.returncode != 0: return []
            issue = json.loads(r.stdout)
            a = (issue or {}).get("assignee") or {}
            login = (a or {}).get("login", "")
            return [login] if login else []
        except Exception:
            return []

    def set_assignee(self, issue_number, login):
        try:
            r = self._run("update", str(issue_number), "--assignee", login)
            return (r.returncode == 0, f"Failed on Gitee: {r.stderr.strip()}" if r.returncode else f"Assigned {login} to Gitee #{issue_number}")
        except Exception as e:
            return False, f"Failed on Gitee: {e}"

    def list_open_issues(self):
        try:
            r = self._run("list", "--state", "open", "--per-page", "50",
                          timeout=gitee_enum_timeout_secs())
            if r.returncode == 0 and r.stdout.strip():
                return {str(i.get("number", i.get("id", ""))): i.get("state", "OPEN") for i in json.loads(r.stdout)}
        except Exception: pass
        return {}

    def list_open_issue_records(self):
        # Paginated: a single 50-row page made every replica outside the window
        # invisible, and an invisible replica reads as "closed" to the gate
        # (raw-20261125T071429Z).
        self.read_health = {"ok": True, "error": "", "partial": False}
        records: dict[str, dict] = {}
        try:
            for page in range(1, 21):
                r = self._run("list", "--state", "open", "--per-page", "100", "--page", str(page),
                              timeout=gitee_enum_timeout_secs())
                if r.returncode != 0:
                    self.read_health = {"ok": False, "partial": True,
                                        "error": f"gitee CLI list failed: {(r.stderr or 'empty response')[:200]}"}
                    return {}
                batch = json.loads(r.stdout or "[]")
                if not isinstance(batch, list):
                    self.read_health = {"ok": False, "partial": True,
                                        "error": "gitee CLI list returned a non-list"}
                    return {}
                for issue in batch:
                    records[str(issue.get("number", issue.get("id", "")))] = open_issue_record(self.name, issue)
                if len(batch) < 100:
                    break
            return records
        except Exception as exc:
            self.read_health = {"ok": False, "partial": True,
                                "error": f"gitee CLI list failed: {str(exc)[:200]}"}
            return {}

# ══════════════════════════════════════════════
# REGISTRATION — new platform? add ONE line here.
# ══════════════════════════════════════════════

register(GitHubHandler())
register(GiteeHandler())
# register(GitLabHandler())   ← example: new platform goes here

# ══════════════════════════════════════════════
# Public API — iterates registry, zero platform hardcoding
# ══════════════════════════════════════════════

def _unavailable_error(platform: str) -> str:
    """Diagnostic text for a platform we cannot reach — never a bare 'unsupported'."""
    return f"{platform} unavailable: {_probe_failure_reason(platform)}"


def available_platforms() -> list[str]:
    return [h.name for h in _handlers()]

def configured_platforms() -> list[str]:
    configured = os.environ.get("FREELY_REPO_PLATFORMS", "").strip()
    if not configured:
        project = os.environ.get("FREELY_PROJECT_ROOT", "").strip()
        if not project:
            resolved = run_text(
                ["git", "rev-parse", "--show-toplevel"],
                capture_output=True,
                text=True,
            )
            project = resolved.stdout.strip() if resolved.returncode == 0 else os.getcwd()
        configured = str(read_config(project).get("FREELY_REPO_PLATFORMS", "")).strip()
    return list(dict.fromkeys(p.strip() for p in configured.split(",") if p.strip()))


def role_env_with_config() -> dict:
    """raw-20261211T144856Z: env wins, otherwise read roles from config.toml.

    The shell wrappers export roles via platform-roles.sh, but Python callers
    (e.g. guarded_pr_update) were invoked without those exports and silently
    fell back to legacy all-platform behaviour — blocking a gitee-primary /
    github-intake repository. Config is the same truth configured_platforms()
    already uses for FREELY_REPO_PLATFORMS.
    """
    env = dict(os.environ)
    project = env.get("FREELY_PROJECT_ROOT", "").strip()
    if not project:
        resolved = run_text(["git", "rev-parse", "--show-toplevel"],
                            capture_output=True, text=True)
        project = resolved.stdout.strip() if resolved.returncode == 0 else os.getcwd()
    config = read_config(project)
    for key in ("FREELY_PRIMARY_PLATFORM", "FREELY_INTAKE_PLATFORMS",
                "FREELY_CI_PLATFORM", "FREELY_CI_REQUIRED"):
        if not env.get(key) and config.get(key):
            env[key] = str(config[key])
    return env


def registry_remote_hosts() -> list[tuple[str, str]]:
    """Registered ``(platform, remote_host)`` pairs — the single host mapping.

    Identity comes from the registry, not from availability: a platform whose
    CLI is missing must still be *detected* from its git remote so onboarding
    can configure it. raw-20261212T045433Z §A: no logic layer may carry its own
    platform→host table.
    """
    pairs: list[tuple[str, str]] = []
    for handler in _registry:
        host = str(getattr(handler, "remote_host", "") or "").strip().lower()
        if host:
            pairs.append((handler.name, host))
    return pairs


def platform_for_remote(url: str) -> str:
    """Platform whose registered remote host matches ``url`` ('' when unknown)."""
    text = str(url or "").strip().lower()
    if not text:
        return ""
    for name, host in registry_remote_hosts():
        if host in text:
            return name
    return ""


def detected_git_remote_platforms(project: str = "") -> list[str]:
    """Platforms visible from `git remote -v`, derived from the handler registry.

    Used to cross-check a possibly-stale worktree `FREELY_REPO_PLATFORMS`: a
    worktree config can lag behind the main clone after a platform onboarding
    (raw-20261201T055620Z). A remote platform that the config omits must never be
    silently skipped. raw-20261212T045433Z §A: the platform→host mapping lives
    only on the registry, so this function has no platform literals.
    """
    args = ["git", "remote", "-v"] if not project else ["git", "-C", str(project), "remote", "-v"]
    try:
        out = run_text(args, capture_output=True, text=True)
    except Exception:
        return []
    text = ((out.stdout or "") + (out.stderr or "")).lower() if out.returncode == 0 else ""
    found: list[str] = []
    for name, host in registry_remote_hosts():
        if host in text and name not in found:
            found.append(name)
    return found


def _issue_write_targets(platform_ids: dict | None = None) -> tuple[list[str], tuple[str, ...]]:
    """Return (required, best_effort) platforms for an issue write.

    With capability roles configured, only the primary receives new issues.
    An *existing* intake replica may be updated/closed best-effort so it is
    not orphaned; a failed best-effort write is a debt, never a hard failure.
    Without roles, every configured platform stays required (legacy).
    """
    configured = configured_platforms()
    roles = resolve_roles(configured, role_env_with_config())
    if not roles.primary:
        return configured, ()
    if roles.primary not in set(configured):
        # §A fail-closed: a declared primary outside the configured list is a
        # configuration conflict, not a licence to write to an unconfigured
        # platform. Emit no required target; callers report the diagnostic
        # (`_write_target_skip_reason`) instead of silently degrading to
        # legacy all-platform mode.
        return [], ()
    refs = platform_ids or {}
    optional = tuple(
        p for p in roles.intake
        if p in configured and refs.get(p) and (isinstance(refs.get(p), dict) and refs[p].get("issue_id"))
    )
    return [roles.primary], optional


def create_issue(local_id: str, title: str, body: str, labels: str = "") -> dict[str, dict]:
    required, optional = _issue_write_targets()
    results = {}
    for platform in required:
        handler = _handler_for(platform)
        if not handler:
            results[platform] = {"status": "error", "error": _unavailable_error(platform)}
            continue
        # Keep the 2-arg call intact when no labels were supplied: custom
        # handlers and existing integrations must not see a new positional arg.
        results[platform] = (
            _safe(handler.create_issue, title, body, labels)
            if labels else _safe(handler.create_issue, title, body)
        )
    skip_reason = _write_target_skip_reason()
    for platform in configured_platforms():
        if platform not in results:
            # Explicit skip (LAWS 4f: no silent omission). Intake is an issue
            # entry point; migration creates its primary issue instead.
            results[platform] = {"status": "skipped", "reason": skip_reason}
    return results


def _write_target_skip_reason() -> str:
    """Why a configured platform received no create (never a bare omission).

    A role/config conflict must not read like an intake skip: the intaking
    mirror message would hide "your primary is not even configured".
    """
    configured = configured_platforms()
    roles = resolve_roles(configured, role_env_with_config())
    if roles.primary and roles.primary not in set(configured):
        return (f"role config conflict: FREELY_PRIMARY_PLATFORM={roles.primary} "
                "is not in configured platforms")
    return "intake issue entry only; create goes to primary"

DOING_LABEL = "doing"


def _primary_first_order(names: list[str]) -> list[str]:
    """Order platform names primary-first, then the rest in their given order.

    §B3: the authoritative platform must be the first element of every read
    mapping so `next(iter(...))` consumers never fall back to configuration
    *order* as if it were the role.
    """
    claim = _claim_platforms()
    head = [name for name in claim if name in names]
    return head + [name for name in names if name not in head]


def _claim_platforms() -> list[str]:
    """Platforms that participate in the `doing` claim.

    With capability roles enabled, the claim is authoritative on the primary
    only (raw-20261207T072749Z §1.6). Labelling intake copies as well used to
    fork labels between platforms: a later `issue-sync update` rewrote GitHub
    labels while Gitee kept `doing`, so reconciliation hard-blocked. Intake is
    an issue entry point, not a claim holder. Without role config, today's
    "every configured platform" behaviour is preserved.
    """
    configured = configured_platforms()
    roles = resolve_roles(configured, role_env_with_config())
    return [roles.primary] if roles.primary else configured


def _registered_handler(platform: str) -> Optional[PlatformHandler]:
    """Registry lookup WITHOUT a probe.

    Identity questions (which remote carries code, which repo does a platform
    point at) must be answerable for a platform whose CLI is momentarily
    unavailable: availability is a separate fact from configuration.
    """
    for handler in _registry:
        if handler.name == platform:
            return handler
    return None


def roles_snapshot() -> dict:
    """Capability roles as one JSON payload — the single shell-facing contract.

    raw-20261212T045433Z §C: `bin/issue-sync*`, `wt-close` and the guarded
    wrappers used to re-derive "primary vs intake" from config.toml on their
    own, so each new platform needed the same edit in four shells. They now
    read this snapshot instead. A resolved role is always a member of the
    configured set; diagnostics stay visible rather than being dropped.
    """
    configured = configured_platforms()
    roles = resolve_roles(configured, role_env_with_config())
    required, best_effort = _issue_write_targets({})
    code = [roles.primary] if roles.primary else list(configured)
    if roles.ci and roles.ci not in code:
        code.append(roles.ci)
    return {
        "configured": list(configured),
        "primary": roles.primary,
        "intake": list(roles.intake),
        "ci": roles.ci,
        "ci_required": bool(roles.ci_required),
        "legacy": bool(roles.legacy),
        "role_based": bool(roles.role_based),
        "claim": _claim_platforms(),
        "required_write": list(required),
        "best_effort_write": list(best_effort),
        "code_delivery": list(dict.fromkeys(code)),
        "diagnostics": list(roles.diagnostics),
    }


def code_remotes() -> dict:
    """Git remotes that may receive CODE (branch push / branch delete).

    Legacy (no roles) keeps every configured platform, which is exactly the old
    "delete the branch everywhere" behaviour. With roles, an intake mirror is
    issue-entry only — deleting a branch there is an unauthorized write that
    used to fail the whole `wt-close` after the merge was already done.
    """
    snapshot = roles_snapshot()
    remotes: list[str] = []
    unresolved: list[str] = []
    for platform in snapshot["code_delivery"]:
        handler = _registered_handler(platform)
        name = handler.remote_name() if handler else ""
        if name:
            if name not in remotes:
                remotes.append(name)
        else:
            unresolved.append(platform)
    return {
        "role_based": snapshot["role_based"],
        "platforms": snapshot["code_delivery"],
        "remotes": remotes,
        "unresolved": unresolved,
    }


def detect_repo_for(platform: str) -> str:
    """`owner/repo` for one platform, through its handler (no shell `gh` call)."""
    handler = _handler_for(platform)
    return handler.detect_repo() if handler else ""


def find_issue_by_title(platform: str, needle: str, state: str = "open") -> dict:
    """Resolve ONE issue number by identity title match.

    Platform-neutral replacement for the `gh issue list --search` /
    `gitee-issue.py list` fallbacks that lived in `issue-sync close` and
    `_gitee_find_by_local_id` (§C). Those call sites hard-coded a platform and
    duplicated the read contract; this one asks the handler.

    A platform outside the claim set is `skipped`, not searched: an intake
    mirror is not an authoritative lookup/close target. A failed read is
    `unknown` — never `absent` (fail-closed; rerun after the platform recovers).
    """
    target = str(needle or "").strip()
    if not target:
        return {"status": "error", "error": "empty title needle"}
    if platform not in _claim_platforms():
        return {"status": "skipped",
                "reason": f"{platform} is not a claim/primary platform; "
                          f"an intake replica is not a lookup target"}
    handler = _handler_for(platform)
    if handler is None:
        return {"status": "error", "error": _unavailable_error(platform)}
    rows = handler.search_issues(target, state=state)
    if rows is None:
        return {"status": "unknown", "error": "platform read failed; not an absence"}
    for row in rows:
        title = str(row.get("title") or "")
        if target in title:
            return {"status": "found", "number": str(row.get("number") or ""),
                    "url": str(row.get("url") or ""), "title": title}
    return {"status": "absent"}


# ── doing claim: read-only status + local ownership ──
# The platform `doing` label is the cross-device truth. A local ownership
# record (.freely/doing-claims/, gitignored) is only a same-machine aid for
# multi-session/harness coordination (raw-20261207T103836Z). Reading status
# must never write: an eager `claim-doing` used as a query used to acquire the
# task as a side effect and block the real wt-create.

def get_session_id() -> str:
    """Best-effort current session identity (raw-20261209T104357Z).

    Degrade: explicit env -> stable ancestor (pid+starttime) -> "none".
    Used for self-vs-other ownership decisions; "none" means undetermined
    and callers must default to self rather than stealing a claim.
    """
    for key in ("FREELY_SESSION_ID", "CODEBUDDY_SESSION_ID", "CLAUDE_SESSION_ID"):
        value = str(os.environ.get(key, "") or "").strip()
        if value:
            return value
    try:
        pid = os.getpid()
        with open(f"/proc/{pid}/stat", encoding="utf-8") as fh:
            fields = fh.read().split()
        starttime = fields[21] if len(fields) > 21 else "?"
        return f"ancestor:{pid}:{starttime}"
    except (OSError, ValueError, IndexError):
        return "none"


def claim_ownership_decision(raw_key: str) -> tuple[bool, str]:
    """Is the current process the owner of a local doing claim?

    Returns (is_self, reason). No local record -> not self. Both session ids
    available -> equality decides. Undetermined -> default self (same-machine
    multi-agent is not further differentiated).
    """
    rec = read_local_ownership(raw_key)
    if rec is None:
        return False, "no_local_claim"
    recorded = str(rec.get("session", "") or "").strip()
    current = get_session_id()
    if not recorded or recorded == "none" or current == "none":
        return True, "undetermined_default_self"
    return (recorded == current), ("same_session" if recorded == current else "other_session")


def _doing_claims_dir() -> Path:
    root = Path(os.environ.get("FREELY_PROJECT_ROOT", os.getcwd()))
    return root / ".freely" / "doing-claims"


def _claim_file(raw_key: str) -> Path:
    return _doing_claims_dir() / f"{raw_key}.json"


def _audit_log(raw_key: str, action: str, detail: dict) -> None:
    """Append an auditable ownership event (who/when/from->to)."""
    try:
        d = _doing_claims_dir()
        d.mkdir(parents=True, exist_ok=True)
        rec = {"raw_key": raw_key, "action": action,
               "at": __import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat(),
               **detail}
        with (d / "audit.jsonl").open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
    except OSError:
        pass


def read_local_ownership(raw_key: str) -> dict | None:
    path = _claim_file(raw_key)
    if not path.is_file():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else None
    except (OSError, ValueError):
        return None


def _claim_lease_minutes() -> int:
    """Lease TTL in minutes; explicit env override, fail-safe default 60."""
    try:
        return max(1, int(os.environ.get("FREELY_CLAIM_LEASE_MINUTES", "60")))
    except (TypeError, ValueError):
        return 60


def _claim_lease_fields() -> dict:
    import datetime as _dt
    now = _dt.datetime.now(_dt.timezone.utc)
    return {"heartbeat_at": now.isoformat(),
            "lease_expires_at": (
                now + _dt.timedelta(minutes=_claim_lease_minutes())).isoformat()}


def claim_is_expired(rec: dict | None, now=None) -> bool:
    """True when a claim has no verifiable live lease (expired or malformed).

    An unreadable timestamp is treated as expired so a stale claim can never
    lock an issue forever; takeovers remain audited via _audit_log.
    """
    if not isinstance(rec, dict):
        return True
    import datetime as _dt
    ref = rec.get("heartbeat_at") or rec.get("updated_at")
    if not ref:
        return True
    try:
        t = _dt.datetime.fromisoformat(str(ref).replace("Z", "+00:00"))
        if t.tzinfo is None:
            t = t.replace(tzinfo=_dt.timezone.utc)
    except (TypeError, ValueError):
        return True
    now = now or _dt.datetime.now(_dt.timezone.utc)
    return now >= t + _dt.timedelta(minutes=_claim_lease_minutes())


def write_local_ownership(raw_key: str, *, session: str = "", agent: str = "",
                          device: str = "", worktree: str = "") -> dict:
    path = _claim_file(raw_key)
    path.parent.mkdir(parents=True, exist_ok=True)
    prev = read_local_ownership(raw_key)
    lease = _claim_lease_fields()
    rec = {
        "raw_key": raw_key,
        "session": str(session or get_session_id()),
        "agent": str(agent or os.environ.get("FREELY_AGENT", "")),
        "device": str(device or os.environ.get("FREELY_DEVICE", "")),
        "harness": str(os.environ.get("FREELY_HARNESS")
                       or os.environ.get("AGENT_AI_TOOL") or ""),
        "worktree": str(worktree),
        "heartbeat_at": lease["heartbeat_at"],
        "lease_expires_at": lease["lease_expires_at"],
        "claimed_at": (prev or {}).get("claimed_at") or __import__("datetime").datetime.now(
            __import__("datetime").timezone.utc).isoformat(),
        "updated_at": __import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat(),
    }
    tmp = path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(rec, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(path)
    _audit_log(raw_key, "claim", {"session": rec["session"], "agent": rec["agent"]})
    return rec


def handoff_local_ownership(raw_key: str, *, to_session: str = "", to_agent: str = "") -> dict | None:
    rec = read_local_ownership(raw_key)
    if rec is None:
        return None
    previous = rec.get("session", "")
    if to_session:
        rec["session"] = str(to_session)
    if to_agent:
        rec["agent"] = str(to_agent)
    rec["previous_session"] = previous
    rec["updated_at"] = __import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat()
    path = _claim_file(raw_key)
    tmp = path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(rec, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(path)
    _audit_log(raw_key, "handoff", {"from": previous, "to": rec.get("session"), "agent": rec.get("agent")})
    return rec


def abandon_local_ownership(raw_key: str) -> bool:
    path = _claim_file(raw_key)
    rec = read_local_ownership(raw_key)
    existed = path.is_file()
    if existed:
        path.unlink()
    _audit_log(raw_key, "abandon", {"session": (rec or {}).get("session", "")})
    return existed


def doing_status(raw_key: str) -> dict:
    """READ-ONLY: report doing-holder state per platform plus local ownership.

    Never writes labels or local records. An unreadable platform is `degraded`
    (debt), never a fabricated absence. Uses the locally recorded ids when
    available so this stays fast under network jitter.

    §B3/B6: every configured replica is *observed*, but `holders` (the blocking
    fact) is restricted to the claim set. Reporting an intake `doing` as a
    holder let `wt_claim_decision` block on a label it could never release
    (IL259A).
    """
    platforms = configured_platforms()
    claim_platforms = _claim_platforms()
    observations: dict[str, dict] = {}
    degraded: list[str] = []
    known = read_local_platform_ids(raw_key)
    for platform in platforms:
        handler = _handler_for(platform)
        if handler is None:
            degraded.append(platform)
            continue
        issue_id = known.get(platform, "")
        if not issue_id:
            resolved, error = _unique_raw_issue(handler, raw_key)
            if error or not resolved:
                degraded.append(platform)
                continue
            issue_id = resolved
        info = _safe(handler.fetch_issue, issue_id)
        labels = [str(x) for x in (info.get("labels") or [])] if isinstance(info, dict) else []
        observations[platform] = {
            "issue_id": issue_id,
            "doing": DOING_LABEL in [x.lower() for x in labels],
        }
    holders = [p for p, o in observations.items()
               if o.get("doing") and p in claim_platforms]
    observed_holders = [p for p, o in observations.items() if o.get("doing")]
    return {
        "raw_key": raw_key,
        "platforms": observations,
        "holders": holders,
        "claim_platforms": claim_platforms,
        # Observation only: intake `doing` never blocks, but it is not hidden.
        "observed_holders": observed_holders,
        "degraded": degraded,
        "local": read_local_ownership(raw_key),
    }


def claim_doing(raw_key: str) -> dict:
    """Cross-device/session claim via the platform `doing` label.

    Design (raw-20261205T084654Z): wt-create's very first platform step. If ANY
    configured platform already carries `doing` on this raw issue, the task is
    already taken -> claim fails and writes NOTHING. Otherwise label `doing` on
    every readable platform and report acquired.

    An unreadable platform is debt, not a fact: it is reported under `degraded`
    and never fabricates a claim. `holders` lists the platforms that already own
    the label (they may be one, several, or all).
    """
    status = doing_status(raw_key)
    # Capability roles (raw-20261207T072749Z §1.6): when configured, only the
    # primary holds the claim. doing_status is a read-only view across all
    # configured replicas; claim must only act on / be blocked by the claim
    # set. Legacy (no roles) keeps every configured platform.
    claim_platforms = _claim_platforms()
    holders = [p for p in status.get("holders", []) if p in claim_platforms]
    degraded = [p for p in status.get("degraded", []) if p in claim_platforms]
    resolved = {
        p: o.get("issue_id", "")
        for p, o in status.get("platforms", {}).items()
        if p in claim_platforms
    }
    if holders:
        return {"claimed": True, "acquired": False, "holders": holders,
                "resolved": resolved, "degraded": degraded}
    registered: list[str] = []
    failures: dict[str, object] = {}
    for platform, issue_id in resolved.items():
        handler = _handler_for(platform)
        if not handler:
            failures[platform] = {"status": "error", "error": "handler unavailable"}
            continue
        add_label = getattr(handler, "add_label", None)
        if not callable(add_label):
            # A handler that cannot label cannot hold the claim: report it as a
            # failed claim instead of crashing the decision (fail-closed debt).
            failures[platform] = {"status": "error",
                                  "error": f"add_label unsupported on {platform}"}
            continue
        result = _safe(add_label, issue_id, DOING_LABEL)
        if isinstance(result, dict) and result.get("status") in ("labelled", "updated"):
            registered.append(platform)
        else:
            failures[platform] = result
    acquired = bool(registered) and not failures
    if acquired:
        write_local_ownership(raw_key)
    return {"claimed": False, "acquired": acquired, "registered": registered,
            "failures": failures, "resolved": resolved, "degraded": degraded}


def wt_claim_decision(raw_key: str) -> tuple[dict, int]:
    """Single decision point for wt-create: read status, then claim if free.

    Returns (result, exit_code):
      0 acquired / resumed     -> safe to create the worktree
      3 blocked by platform doing holder
      3 blocked by another session's local ownership
      1 read degraded (debt, not fact) -> also safe to proceed, reported
    A status query alone (doing_status) never writes; only the final free-path
    calls claim_doing (raw-20261207T103836Z).
    """
    status = doing_status(raw_key)
    holders = status.get("holders", [])
    local = status.get("local") or {}
    current_session = get_session_id()
    local_session = str(local.get("session", "") or "")
    expired = claim_is_expired(local)
    if holders:
        if local_session and local_session == current_session and not expired:
            return {**status, "decision": "resume",
                    "message": "same session; live platform doing claim; resuming"}, 0
        return {**status, "decision": "platform_claimed",
                "message": "platform doing holder(s): " + ", ".join(holders)}, 3
    if local_session and current_session and local_session != current_session and not expired:
        return {**status, "decision": "local_owned",
                "message": "locally owned by session " + local_session}, 3
    if local_session and current_session and local_session != current_session and expired:
        _audit_log(raw_key, "takeover", {"from_session": local_session,
                                         "to_session": current_session})
    if local_session and local_session == current_session and current_session:
        # same session re-run: idempotent resume, no new writes
        return {**status, "decision": "resume", "message": "same session; resuming"}, 0
    claim = claim_doing(raw_key)
    if claim.get("claimed"):
        return {**status, "decision": "platform_claimed", "claim": claim,
                "message": "platform doing holder(s): " + ", ".join(claim.get("holders", []))}, 3
    if claim.get("acquired"):
        return {**status, "decision": "acquired", "claim": claim}, 0
    return {**status, "decision": "degraded", "claim": claim,
            "message": "claim incomplete (degraded); proceeding with sync-debt"}, 1


def release_doing(raw_key: str, *, human_authorized: bool = False, reason: str = "",
                  for_close: bool = False) -> dict:
    """Remove the `doing` label from the authoritative claim set (wt-close / dropped).

    Mirrors ``claim_doing``: with roles configured, only the primary ever
    carries the label, so release normally touches only the primary. Ownership
    is checked first (raw-20261209T104357Z): a claim that is not demonstrably
    ours may only be released with explicit human authorization.

    raw-20261210T050149Z: on a successful CLOSE the close action itself is
    authorization, so ``for_close=True`` treats a missing local claim as self
    and sweeps every configured platform (to clear historical residue on
    intake mirrors). An explicit ``other_session`` claim still needs human
    authorization.
    """
    is_self, ownership_reason = claim_ownership_decision(raw_key)
    if for_close and ownership_reason == "no_local_claim":
        is_self, ownership_reason = True, "close_action_self"
    if not is_self and not human_authorized:
        return {"released": [], "blocked": True, "ownership": ownership_reason,
                "reason": "not_owner; pass --human-authorized --reason '<original words>' to override",
                "failures": {"ownership": "unauthorized_release"}}
    platforms = configured_platforms() if for_close else _claim_platforms()
    released: list[str] = []
    degraded: list[str] = []
    failures: dict[str, object] = {}
    for platform in platforms:
        handler = _handler_for(platform)
        if not handler:
            degraded.append(platform)
            continue
        issue_id, error = _unique_raw_issue(handler, raw_key)
        if error or not issue_id:
            degraded.append(platform)
            continue
        result = _safe(handler.remove_label, issue_id, DOING_LABEL)
        if isinstance(result, dict) and result.get("status") in ("unlabelled", "updated"):
            released.append(platform)
        else:
            failures[platform] = result
    return {"released": released, "failures": failures, "degraded": degraded,
            "ownership": ownership_reason, "human_authorized": bool(human_authorized),
            "reason": str(reason)}


def gitee_close_guidance(issue_number: str, error: str = "") -> str:
    """raw-20261212T054514Z: actionable diagnosis for a failed gitee close.

    Gitee `PATCH /issues/{n}` returns 404 both when the issue does not exist
    and when it is already closed/removed; the bare 404 is not actionable.
    Gitee v5 `list` WITHOUT --state returns issues of ALL states, so it is the
    right probe for "absent vs already closed". Keep the probe commands here
    (single source) so CLI and issue-sync never drift.
    """
    repo = os.environ.get("GITEE_REPO", "zhaoquan/freely")
    lines = [
        f"gitee 副本 {issue_number} 关闭失败：{error or '(无原始错误)'}",
        "请用以下命令自查（不传 state 会返回 open+closed 全部状态）：",
        f"  python3 docs/system/workspace/scripts/runtime/gitee-issue.py --repo {repo} list --state '' --per-page 100 --page 1 | grep {issue_number}",
        f"  python3 docs/system/workspace/scripts/runtime/gitee-issue.py --repo {repo} get {issue_number}",
        "- 查无此 issue：平台副本已被删除/迁移 → 同步本地 platform_ids 到真实副本后重试 issue-sync。",
        "- state=closed：平台已是关闭态 → 同步本地 platform_state=closed 后重试。",
    ]
    return "\n".join(lines)


def close_issue(local_id: str, platform_ids: dict = None, close_reason: str = "", comment_body: str = "") -> dict[str, dict]:
    required, optional = _issue_write_targets(platform_ids)
    results = {}
    for platform in list(required) + list(optional):
        best_effort = platform in optional
        h = _handler_for(platform)
        if not h:
            result = {"status": "error", "error": _unavailable_error(platform)}
            results[platform] = {**result, "best_effort": True} if best_effort else result
            continue
        pid = (platform_ids or {}).get(platform, {})
        issue_id = pid.get('issue_id', '') if isinstance(pid, dict) else str(pid or '')
        if not issue_id:
            result = {'status': 'error', 'error': f'no issue_id for {platform}'}
            results[platform] = {**result, "best_effort": True} if best_effort else result
            continue
        result = _safe(h.close_issue, issue_id, close_reason, comment_body)
        results[platform] = {**result, "best_effort": True} if best_effort else result
    # raw-20261210T050149Z: closing authorizes doing release. Keep it inside
    # the successful close path so every entry point (including lifecycle
    # close-platforms / close-linked / close-multi) frees the label.
    try:
        release_doing(local_id, for_close=True, reason=close_reason or "closed")
    except Exception as exc:  # noqa: BLE001 - release is best-effort after close
        pass
    return results


# Platforms whose close command can carry the closing note themselves.  They
# must not also receive an explicit add_comment, or the audit note is posted
# twice on the same issue.
_CLOSE_WITH_COMMENT_PLATFORMS = {"gitee"}


def close_dropped(raw_key: str, platform_ids: dict = None, comment_body: str = "") -> dict[str, dict]:
    """Drop a raw: comment the closing reason on every OPEN replica, then close
    each as ``not planned``.

    Atomic on the comment step — this is the fail-atomic contract from
    raw-20261114T101138Z (#4653): if any platform comment fails, no platform is
    closed, so the caller (wt-close --force) can abort without deleting the
    worktree.  The returned mapping carries a ``_dropped`` marker when the
    comment step failed, which the CLI turns into a non-zero exit code.
    """
    _assert_raw_close_legal(raw_key)  # fail-closed B1 gate (raw-20261208T074051Z)

    resolved: dict[str, dict] = {}
    failures: dict[str, dict] = {}
    debt: dict[str, dict] = {}
    # raw-20261212T045433Z §B2/B3: dropping a raw is replica-driven, not
    # target-driven. Discovery has to look at the *mirror* set too, because an
    # intake replica that already exists must be closed — an orphaned mirror is
    # worse than none — while a mirror with no replica is simply absent, so this
    # path still never creates a new intake write. The required/best-effort
    # split itself stays with the single write-target resolver, fed by the refs
    # discovery actually found (legacy: every configured platform, unchanged).
    _reachable = configured_platforms()
    _drop_roles = resolve_roles(_reachable, role_env_with_config())
    if _drop_roles.primary:
        platforms = [p for p in _reachable
                     if p == _drop_roles.primary or p in _drop_roles.intake]
    else:
        platforms = list(_reachable)
    for platform in platforms:
        # Role-based: a mirror we cannot read/claim is debt, never a drop
        # blocker — only the primary can veto the drop.
        best_effort = bool(_drop_roles.primary) and platform in _drop_roles.intake
        handler = _handler_for(platform)
        if not handler:
            entry = {"status": "error", "error": _unavailable_error(platform)}
            if best_effort:
                debt[platform] = {**entry, "best_effort": True}
            else:
                failures[platform] = entry
            continue
        issue_id, error = _unique_raw_issue(handler, raw_key)
        if error:
            entry = {"status": "error", "error": error}
            if best_effort:
                debt[platform] = {**entry, "best_effort": True}
            else:
                failures[platform] = entry
            continue
        resolved[platform] = {"issue_id": issue_id}
    if failures:
        return {
            platform: failures.get(
                platform,
                {"status": "blocked", "error": "raw key resolution failed on another configured platform"},
            )
            for platform in platforms
        }
    # Step A: comment first on platforms whose close command cannot carry the
    # closing note.  Gitee closes with `--comment`, so an extra add_comment
    # there would duplicate the audit note.
    comment_targets = {
        platform: ref for platform, ref in resolved.items()
        if platform not in _CLOSE_WITH_COMMENT_PLATFORMS
    }
    comment_results = (
        add_comment(f"raw-{raw_key}", comment_targets, comment_body)
        if comment_targets else {}
    )
    for platform, res in comment_results.items():
        if res.get("status") not in ("created", "skipped"):
            # Fail-atomic (#4653) covers every discovered replica, mirror
            # included: aborting the drop while any replica still lacks its
            # closing note is the only way the caller can keep the worktree.
            comment_results["_dropped"] = {
                "status": "comment_failed",
                "error": f"comment blocked on {platform}: {res.get('error', '')}",
            }
            return comment_results
    # Step B: close every replica as not-planned. close_issue re-derives the
    # required/best-effort split from these refs through the single
    # write-target resolver, so the role policy is not duplicated here.
    close_results = close_issue(
        f"raw-{raw_key}", resolved, close_reason="not planned", comment_body=comment_body
    )
    merged = {**comment_results, **close_results}
    if debt:
        merged["_best_effort_debt"] = debt
    return merged


def _issue_id(reference: object) -> str:
    value = reference.get("issue_id", "") if isinstance(reference, dict) else reference
    value = str(value or "").strip()
    return value if value and value != "?" else ""



_RAW_TITLE_IDENTITY = re.compile(r"^\[raw-([0-9]{8}T[0-9]{4,6}Z)\]", re.IGNORECASE)


def _resolve_raw_identity(matches, raw_key: str):
    """Resolve one canonical raw replica identity from search matches.

    Identity is the issue title prefix ``[RAW-<key>]``; a body reference from
    another issue is not an identity declaration.  Prefer a unique
    title-prefix match, keep several genuine identities fail-closed as
    ``ambiguous``, and preserve the historical single-match fallback for
    legacy issues that do not carry the canonical prefix.
    """
    key = str(raw_key or "").strip().lower()
    candidates = [match for match in matches if isinstance(match, dict)]
    prefixed = []
    for match in candidates:
        title = str(match.get("title") or "").strip()
        found = _RAW_TITLE_IDENTITY.match(title)
        if found and found.group(1).lower() == key:
            prefixed.append(match)
    if len(prefixed) == 1:
        return prefixed[0], ""
    if len(prefixed) > 1:
        return None, f"raw key {raw_key} is ambiguous: {len(prefixed)} canonical title matches"
    if len(candidates) == 1:
        return candidates[0], ""
    if not candidates:
        return None, f"raw key {raw_key} not found"
    return None, f"raw key {raw_key} is ambiguous: {len(candidates)} matches"


def _unique_raw_issue(handler: PlatformHandler, raw_key: str) -> tuple[str, str]:
    found = _safe(handler.search_raw_issue, raw_key)
    if not isinstance(found, dict):
        return "", f"raw key {raw_key} not found"
    matches = found.get("matches")
    if matches is not None:
        if not isinstance(matches, list):
            return "", f"raw key {raw_key} not found"
        match, error = _resolve_raw_identity(matches, raw_key)
        if match is None:
            return "", error
        found = match
    issue_id = str(found.get("issue_number", found.get("issue_id", "")) or "").strip()
    if not issue_id or issue_id == "?":
        return "", f"raw key {raw_key} did not resolve uniquely"
    return issue_id, ""


def close_issue_by_raw_key(raw_key: str, platform_ids: dict = None) -> dict[str, dict]:
    """Close all configured copies after completing the raw-key identity mapping.

    `platform_ids` is only a cache.  Resolution happens for every missing cache
    entry before any platform close, preventing a partial lookup from becoming a
    single-platform guess.
    """
    _assert_raw_close_legal(raw_key)  # fail-closed B1 gate (raw-20261208T074051Z)

    resolved = {}
    failures = {}
    debt = {}
    # §B2: required = primary, intake mirrors best-effort (see close_dropped).
    required, optional = _issue_write_targets(platform_ids)
    platforms = list(required) + list(optional)
    for platform in platforms:
        best_effort = platform in optional
        handler = _handler_for(platform)
        if not handler:
            entry = {"status": "error", "error": _unavailable_error(platform)}
            if best_effort:
                debt[platform] = {**entry, "best_effort": True}
            else:
                failures[platform] = entry
            continue
        issue_id, error = _unique_raw_issue(handler, raw_key)
        if error:
            entry = {"status": "error", "error": error}
            if best_effort:
                debt[platform] = {**entry, "best_effort": True}
            else:
                failures[platform] = entry
            continue
        resolved[platform] = {"issue_id": issue_id}
    if failures:
        return {
            platform: failures.get(
                platform,
                {"status": "blocked", "error": "raw key resolution failed on another configured platform"},
            )
            for platform in platforms
        }
    results = close_issue(f"raw-{raw_key}", resolved)
    if debt:
        results["_best_effort_debt"] = debt
    return results

def add_comment(local_id: str, platform_ids: dict = None, comment_body: str = "") -> dict[str, dict]:
    """Comment on the write targets: primary required, intake mirrors best-effort.

    raw-20261212T045433Z §B2: the old loop walked every available handler, so a
    configured intake replica received authoritative comments and any intake
    failure looked like a hard failure. Targets now come from the single write
    resolver; an intake mirror is only mirrored (and its failure recorded as
    `best_effort` debt), never required.
    """
    required, optional = _issue_write_targets(platform_ids)
    results = {}
    for platform in list(required) + list(optional):
        best_effort = platform in optional
        h = _handler_for(platform)
        pid = (platform_ids or {}).get(platform, {})
        issue_id = pid.get('issue_id', '') if isinstance(pid, dict) else str(pid or '')
        if not h or not issue_id:
            result = {'status': 'skipped', 'error': f'no issue_id for {platform}'}
            results[platform] = {**result, 'best_effort': True} if best_effort else result
            continue
        try:
            state = h.get_issue_state(issue_id)
            if state and state.lower() == "closed":
                result = {"status": "blocked", "error": f"Issue #{issue_id} is CLOSED on {platform}."}
                results[platform] = {**result, "best_effort": True} if best_effort else result
                continue
            result = _safe(h.add_comment, issue_id, comment_body)
            results[platform] = {**result, "best_effort": True} if best_effort else result
        except Exception as e:
            result = {"status": "error", "error": str(e)[:200]}
            results[platform] = {**result, "best_effort": True} if best_effort else result
    return results

def update_issue(local_id: str, platform_ids: dict, title: str = "", body: str = "") -> dict[str, dict]:
    required, optional = _issue_write_targets(platform_ids)
    results = {}
    for platform in list(required) + list(optional):
        best_effort = platform in optional
        handler = _handler_for(platform)
        if not handler:
            result = {"status": "error", "error": _unavailable_error(platform)}
            results[platform] = {**result, "best_effort": True} if best_effort else result
            continue
        reference = (platform_ids or {}).get(platform, {})
        issue_id = reference.get("issue_id", "") if isinstance(reference, dict) else str(reference or "")
        if not issue_id:
            result = {"status": "error", "error": f"no issue_id for {platform}"}
            results[platform] = {**result, "best_effort": True} if best_effort else result
            continue
        result = _safe(handler.update_issue, issue_id, title, body)
        results[platform] = {**result, "best_effort": True} if best_effort else result
    return results

def search_raw_issue(raw_key: str) -> dict[str, dict]:
    """Search configured platforms for a raw replica.

    A transport failure used to be silently dropped here (non-dict / None
    handler result), so a caller could not tell "platform unreadable" from
    "no replica" and could re-create an existing issue or hard-block on a
    phantom `missing` (raw-20261207T072749Z §1.2, extending
    raw-20261207T055200Z). Preserve such platforms as explicit `unknown`
    so `_discover_one` / the gate can report degraded debt, never absence.
    """
    results = {}
    for h in _primary_handlers():
        info = _safe(h.search_raw_issue, raw_key)
        if isinstance(info, dict):
            results[h.name] = info
        else:
            # None / non-dict => transport returned no observation.
            detail = "" if info is None else str(info)[:200]
            results[h.name] = {
                "status": "unknown",
                "reason": "search transport returned no observation",
                "error": detail or "search transport failure",
            }
    return results


def compile_search_intent(platform: str, keywords, state: str = "open", repo: str = "") -> str:
    """Compile a platform-neutral keyword intent into a platform query string.

    raw-20261208T063451Z: GitHub treats spaces as AND and needs explicit OR;
    Gitee treats spaces as OR and rejects a literal '+' between terms. The
    caller passes an intent list (or a string with explicit 'OR' tokens);
    this function never hardcodes a platform list.
    """
    if isinstance(keywords, str):
        terms = [t for t in re.split(r"\s+", keywords.strip()) if t]
    else:
        terms = [str(t).strip() for t in (keywords or []) if str(t).strip()]
    if not terms:
        return ""
    upper = [t.upper() for t in terms]
    if "OR" in upper:
        parts = []
        group = []
        for t in terms:
            if t.upper() == "OR":
                if group:
                    parts.append(" ".join(group))
                    group = []
            else:
                group.append(t)
        if group:
            parts.append(" ".join(group))
        if platform == "github":
            q = " OR ".join(parts)
            return f"{q} is:issue is:{state}" + (f" repo:{repo}" if repo else "")
        # Gitee: comma/space both mean OR; spaces are the canonical form.
        return " ".join(parts)
    # No explicit OR: GitHub defaults to AND; Gitee's space is OR but the
    # intent remains the same term list (documented in B0 §0 table).
    q = " ".join(terms)
    if platform == "github":
        return f"{q} is:issue is:{state}" + (f" repo:{repo}" if repo else "")
    return q


def search_all_platform_open_issue(keywords, state: str = "open", repo: str = "") -> dict:
    """Search open issues across every configured platform (B0 broad search).

    Returns ``{"results": [...], "platforms": {name: "ok"|"unknown"}}``.
    Each result carries platform, issue_id, title, url, state, labels and the
    matched keyword list. Dedup is by (platform, issue_id), raw-key and I-id.
    A platform read failure is "unknown" — never a fabricated empty result.
    """
    results: list[dict] = []
    statuses: dict[str, str] = {}
    seen: set[tuple[str, str]] = set()
    seen_identity: dict[str, str] = {}
    for platform in configured_platforms():
        handler = _handler_for(platform)
        if handler is None:
            statuses[platform] = "unknown"
            continue
        query = compile_search_intent(platform, keywords, state=state, repo=repo)
        found = _safe(handler.search_issues, query, state) if hasattr(handler, "search_issues") else None
        # `_safe()` returns an error dict on transport failure. A dict is not an
        # issue list: iterating it yields string keys, which used to raise
        # AttributeError and abort the whole broad search. Honour the contract
        # above — a platform read failure is "unknown", never a crash.
        if not isinstance(found, list):
            statuses[platform] = "unknown"
            continue
        statuses[platform] = "ok"
        for issue in found:
            if not isinstance(issue, dict):
                continue
            issue_id = str(issue.get("number", "") or "")
            if not issue_id:
                continue
            key = (platform, issue_id)
            if key in seen:
                continue
            title = str(issue.get("title", "") or "")
            identity = re.search(r"\[(?:RAW|I)-([^\]]+)\]", title, re.IGNORECASE)
            if identity:
                ident = identity.group(1).upper()
                if ident in seen_identity:
                    continue
                seen_identity[ident] = f"{platform}:{issue_id}"
            seen.add(key)
            labels = issue.get("labels") or []
            results.append({
                "platform": platform,
                "issue_id": issue_id,
                "title": title,
                "url": str(issue.get("url", "") or ""),
                "state": str(issue.get("state", "") or "").upper() or state.upper(),
                "labels": [str(x) for x in labels],
                "matched_keywords": [str(k) for k in (keywords if not isinstance(keywords, str) else keywords.split())],
            })
    return {"results": results, "platforms": statuses}

def fetch_issue(platform: str, issue_number: str) -> dict:
    h = _handler_for(platform)
    return h.fetch_issue(issue_number) if h else {}


# ── Bounded, jittered reads ──
#
# A transport failure is not an observation: the platform may be fine and the
# path to it may not.  We retry a few times with jittered backoff before we
# report `unknown`, and we never retry terminal answers (auth / not found),
# because retrying those only adds latency and hides the real cause.

_READ_ATTEMPTS = 3
_READ_BACKOFF = (0.5, 1.5)
_TERMINAL_MARKERS = ("authentication", "bad credentials", "401 unauthorized", "not found", "404")


def _retryable(message: str) -> bool:
    lowered = (message or "").lower()
    return not any(marker in lowered for marker in _TERMINAL_MARKERS)


def _retry_read(operation, attempts: int | None = None):
    """Run one transport read, retrying transient failures. Returns (value, error)."""
    budget = attempts or _READ_ATTEMPTS
    last = ""
    for index in range(budget):
        try:
            value = operation()
        except Exception as exc:  # transport exceptions are not observations
            last = (str(exc) or exc.__class__.__name__)[:200]
        else:
            if value is not None:
                return value, ""
            last = last or "empty response"
        if index + 1 >= budget or not _retryable(last):
            break
        time.sleep(_READ_BACKOFF[min(index, len(_READ_BACKOFF) - 1)] + random.uniform(0, 0.15))
    return None, last or "unreadable"


def read_local_platform_ids(raw_key: str) -> dict[str, str]:
    """Read known replica ids from the local raw document (no network).

    Reconciliation only needs to confirm the replicas it already knows about.
    Full server-side enumeration (Gitee has none, so it pages every issue) is
    both slow and fragile under network jitter; a recorded id turns that into
    one direct fetch (raw-20261207T212131Z). Missing/unreadable records simply
    yield an empty dict so callers fall back to the original search path.
    """
    root = Path(os.environ.get("FREELY_PROJECT_ROOT", os.getcwd()))
    issue_file = root / "docs" / "B1-docs" / f"raw-{raw_key}" / "issue.md"
    ids: dict[str, str] = {}
    if not issue_file.is_file():
        return ids
    try:
        text = issue_file.read_text(encoding="utf-8")
    except OSError:
        return ids
    # Parse the frontmatter block the same way the rest of the lifecycle does.
    parts = text.split("---", 2)
    if len(parts) < 3:
        return ids
    try:
        import yaml
        meta = yaml.safe_load(parts[1]) or {}
    except Exception:
        return ids
    pid = meta.get("platform_ids") if isinstance(meta, dict) else None
    if not isinstance(pid, dict):
        return ids
    # Walk the recorded keys directly: this helper must also work when called
    # with a project root that has no local config (e.g. a test fixture), where
    # configured_platforms() would be empty.
    for platform, info in pid.items():
        if isinstance(info, dict):
            value = str(info.get("issue_id", "") or "").strip()
        else:
            value = str(info or "").strip()
        if value and value.lower() != "none":
            ids[str(platform)] = value
    return ids


def fetch_known_replica_records(raw_key: str) -> dict[str, dict]:
    """Fetch only the replicas recorded in the local raw document.

    Same record shape as ``list_open_issue_records`` so consumers that filter
    by title identity can reuse it without change. Uses one direct fetch per
    platform instead of paging every issue (raw-20261207T212131Z).
    """
    records: dict[str, dict] = {}
    ids = read_local_platform_ids(raw_key)
    for platform, issue_id in ids.items():
        handler = _handler_for(platform)
        if handler is None:
            continue
        details, error = _retry_read(lambda: handler.fetch_issue(issue_id))
        if not isinstance(details, dict) or not details:
            continue
        records[f"{platform}:{issue_id}"] = {
            "platform": platform,
            "issue_id": issue_id,
            "title": details.get("title", ""),
            "body": details.get("body", ""),
            "state": details.get("state", "OPEN"),
        }
    return records


def _discover_one(platform: str, raw_key: str) -> dict:
    """Read a single platform replica. Uncertainty is `unknown`, never `missing`."""
    handler = _handler_for(platform)
    if handler is None:
        return {"status": "unknown", "reason": "transport_unavailable",
                "error": "configured platform unavailable"}

    # Fast path: if the local raw already records this platform's replica id,
    # confirm it directly instead of enumerating every platform issue. One
    # fetch is enough; the identity check below still decides ok/missing.
    known = read_local_platform_ids(raw_key).get(platform, "")
    if known:
        details, error = _retry_read(lambda: handler.fetch_issue(known))
        if isinstance(details, dict) and details and is_identity_title(details.get("title", ""), raw_key):
            return {
                "status": "ok", "raw_key": f"raw-{raw_key}", "issue_id": known,
                "url": details.get("url", ""), **details,
            }
        # Known id stale or unreadable -> fall through to real search. Never
        # turn a failed direct read into `missing` (absence must be verified).

    found, error = _retry_read(lambda: handler.search_raw_issue(raw_key))
    if not isinstance(found, dict):
        return {"status": "unknown", "reason": "search_unreadable", "error": error or "raw search failed"}
    matches = found.get("matches")
    if not isinstance(matches, list):
        return {"status": "unknown", "reason": "search_unreadable", "error": "raw search returned no match set"}
    issue, identity_error = _resolve_raw_identity(matches, raw_key)
    if issue is None:
        if "not found" in identity_error:
            return {"status": "missing", "reason": "absent", "error": identity_error}
        return {"status": "ambiguous", "reason": "duplicate_matches", "error": identity_error}
    issue_id = str(issue.get("issue_number", issue.get("issue_id", "")) or "")
    if not issue_id:
        return {"status": "unknown", "reason": "fetch_unreadable", "error": "raw replica fetch failed"}
    details, error = _retry_read(lambda: handler.fetch_issue(issue_id))
    if not isinstance(details, dict) or not details:
        return {"status": "unknown", "reason": "fetch_unreadable", "error": error or "raw replica fetch failed"}
    return {
        "status": "ok", "raw_key": f"raw-{raw_key}", "issue_id": issue_id,
        "url": issue.get("url", ""), **details,
    }


def discover_raw_replicas(raw_key: str) -> dict[str, dict]:
    """Read every configured platform once; never convert uncertainty into absence.

    Platforms are read concurrently so one slow path cannot delay the others.
    §B3: the mapping is ordered primary-first, so every `next(iter(...))`
    consumer resolves the authoritative platform without re-deciding the role.
    """
    platforms = _primary_first_order(configured_platforms())
    if len(platforms) <= 1:
        return {platform: _discover_one(platform, raw_key) for platform in platforms}
    with concurrent.futures.ThreadPoolExecutor(max_workers=min(4, len(platforms))) as pool:
        futures = {platform: pool.submit(_discover_one, platform, raw_key) for platform in platforms}
        return {platform: futures[platform].result() for platform in platforms}

def fetch_issue_state(platform: str, issue_number: str) -> Optional[str]:
    h = _handler_for(platform)
    return h.get_issue_state(issue_number) if h else None

def list_open_issues(platforms: list[str] = None) -> dict[str, str]:
    result = {}
    targets = [h for h in _handlers() if platforms is None or h.name in platforms]
    for h in targets:
        result.update(_safe(h.list_open_issues) or {})
    return result

def list_open_issue_records(platforms: list[str] = None) -> dict[str, dict]:
    """Merge per-platform OPEN issue records, preserving read-failure signals.

    Healthy path is unchanged: a plain ``{platform:issue_id -> record}`` dict
    (e.g. 57 GitHub + 50 Gitee = 107) with no extra keys. On ANY read failure
    the result additionally carries ``__degraded__`` with the failing platform
    and its error, so the existing consumer in task-lifecycle-scan.py can set
    platform_health=degraded instead of acting on a partial list.
    """
    records: dict[str, dict] = {}
    degraded: list[dict] = []
    targets = [h for h in _handlers() if platforms is None or h.name in platforms]
    for h in targets:
        try:
            result = h.list_open_issue_records() or {}
        except Exception as exc:
            # _safe() used to turn an exception into {'status': 'error', ...},
            # which the old loop then expanded as issue records (TypeError or
            # fabricated entries). Record the failure explicitly instead.
            degraded.append({"platform": h.name, "error": str(exc)[:200]})
            continue
        if not isinstance(result, dict):
            degraded.append({"platform": h.name, "error": "read returned a non-dict"})
            continue
        health = getattr(h, "read_health", None)
        if isinstance(health, dict) and health.get("ok") is False:
            degraded.append({"platform": h.name,
                             "error": str(health.get("error") or "unreadable")[:200]})
        for issue_id, record in result.items():
            if not isinstance(record, dict):
                continue  # never treat an error/status object as an issue
            records[f"{h.name}:{issue_id}"] = {"issue_id": str(issue_id), **record}
    if degraded:
        records["__degraded__"] = {
            "platform": ",".join(item["platform"] for item in degraded),
            "platforms": [item["platform"] for item in degraded],
            "error": "; ".join(f"{item['platform']}: {item['error']}" for item in degraded)[:400],
            "ok": False,
            "partial": True,
        }
    return records

def get_assignees(platform: str, issue_number: str) -> list[str]:
    h = _handler_for(platform)
    return h.get_assignees(issue_number) if h else []


def _replica_summary(records: dict, local_id: str, kind: str = "linked") -> dict:
    """Lazy import: embedders that only need create/close must not be forced to
    package the lifecycle tree alongside the adapter (issue-sync-bootstrap does
    exactly that)."""
    from replica_truth import summarize

    return summarize(records, local_id, kind)


def find_open_replicas_by_local_id(local_id: str, kind: str = "linked") -> dict:
    """READ-ONLY: every OPEN platform replica that belongs to ``local_id``.

    This is the truth the worktree gate must use instead of the local
    ``platform_state`` cache (raw-20261125T071429Z). A platform read failure is
    reported as ``ok: False`` — never as "no replicas" — because treating an
    unavailable platform as clean is exactly how an OPEN issue survived
    ``wt-close``.
    """
    configured = configured_platforms()
    summary = _replica_summary(list_open_issue_records(configured or None), local_id, kind)
    # `_handlers()` only contains platforms that probed successfully. A platform
    # that is CONFIGURED but unavailable must not vanish from the check: an
    # unreadable platform is not an empty one.
    detected = {handler.name for handler in _handlers()}
    missing = [platform for platform in configured if platform not in detected]
    if missing:
        summary["ok"] = False
        summary["degraded"] = list(summary.get("degraded") or []) + [
            {"platform": platform, "error": "configured but handler unavailable"}
            for platform in missing
        ]
    # raw-20261201T061313Z: a platform visible in git remotes but absent from
    # FREELY_REPO_PLATFORMS was never scanned. Reporting closure while an
    # unconfigured twin may still be OPEN is self-certification; report it as
    # uncovered (fail-closed) instead of silently skipping it.
    remote_platforms = detected_git_remote_platforms()
    uncovered = [p for p in remote_platforms if p not in configured]
    if uncovered:
        summary["ok"] = False
        summary["degraded"] = list(summary.get("degraded") or []) + [
            {"platform": p,
             "error": "present in git remotes but not configured (FREELY_REPO_PLATFORMS)"}
            for p in uncovered
        ]
    return summary


def close_local_id(local_id: str, platform_ids: dict = None,
                   close_reason: str = "completed", kind: str = "linked") -> dict:
    """Close EVERY OPEN replica of ``local_id``, mapped or not.

    ``close_issue``/``close-multi`` only close ids listed in the document's
    ``platform_ids``. A replica created before the mapping existed (or created
    twice by an unscoped run) therefore stayed OPEN forever while the local
    cache claimed ``closed``. This resolver unions the platform truth with the
    document mapping, so the retirement step and the gate agree on the same set.

    A platform with no replica reports ``absent`` (nothing to close, still
    healthy). A platform that cannot be read reports ``error`` and the caller
    MUST NOT certify closure. §B1: the write targets come from the single
    resolver, so intake mirrors are closed best-effort while the primary close
    stays required.
    """
    required, optional = _issue_write_targets(platform_ids)
    return _close_from_truth(find_open_replicas_by_local_id(local_id, kind),
                             platform_ids, close_reason,
                             required=required, optional=optional)


def _close_from_truth(truth: dict, platform_ids: dict = None,
                      close_reason: str = "completed", required=None,
                      optional=None) -> dict:
    """Closure body shared by single-id and batch entry points.

    ``truth`` is always produced by ``replica_truth.summarize`` — the single
    source of replica identity. Callers never assemble ``platform_ids`` by hand.
    §B1/B4: required = primary, intake mirrors are ``best_effort`` so a failed
    mirror close is recorded as debt and never blocks retirement.
    """
    results: dict[str, dict] = {}
    if required is None or optional is None:
        required, optional = _issue_write_targets(platform_ids)
    optional = set(optional or ())
    # Replicas discovered from platform truth (not from the document mapping)
    # may exist on intake mirrors. Mirror that close best-effort so the mirror
    # is not orphaned, while `required` stays exactly what the resolver said.
    for platform, items in (truth.get("replicas") or {}).items():
        if items and platform not in required:
            optional.add(platform)
    targets = list(required) + [p for p in sorted(optional) if p not in required]
    if not truth.get("ok"):
        detail = str((truth.get("degraded") or [{}])[0].get("error", "platform unreadable"))[:200]
        return {platform: {"status": "error", "error": f"platform unreadable: {detail}"}
                for platform in targets}
    for platform in targets:
        best_effort = platform in optional
        handler = _handler_for(platform)
        if not handler:
            result = {"status": "error", "error": _unavailable_error(platform)}
            results[platform] = {**result, "best_effort": True} if best_effort else result
            continue
        ids = [item["issue_id"] for item in truth["replicas"].get(platform, [])]
        mapped = _issue_id((platform_ids or {}).get(platform, {}))
        if mapped and mapped not in ids:
            ids.append(mapped)
        if not ids:
            results[platform] = {"status": "absent", "issue_ids": []}
            continue
        closed: list[str] = []
        failures: list[str] = []
        for issue_id in ids:
            outcome = _safe(handler.close_issue, issue_id, close_reason, "")
            if isinstance(outcome, dict) and outcome.get("status") == "closed":
                closed.append(issue_id)
            else:
                error = outcome.get("error", "") if isinstance(outcome, dict) else str(outcome)
                failures.append(f"{issue_id}: {error}")
        if failures:
            result = {"status": "error", "issue_ids": closed,
                      "error": "; ".join(failures)[:300]}
            results[platform] = {**result, "best_effort": True} if best_effort else result
        else:
            results[platform] = {"status": "closed", "issue_ids": closed}
    return results


def _close_local_id_exit_code(results: object) -> int:
    """0 = every required platform closed or had nothing to close; 3 = mixed; 1 = all failed.

    §B4: intake mirrors are best-effort. Their failure is debt, so an item
    tagged `best_effort` never turns a successful primary close into a failure.
    """
    if not isinstance(results, dict) or not results:
        return 1
    healthy = {"closed", "absent"}
    required_items = [item for item in results.values()
                      if isinstance(item, dict) and not item.get("best_effort")]
    if not required_items:
        return 0  # nothing required failed; mirror debt only
    statuses = [item.get("status") for item in required_items]
    good = [status for status in statuses if status in healthy]
    if len(good) == len(statuses):
        return 0
    return 3 if good else 1


def close_local_ids(local_ids: list, kind: str = "linked",
                    close_reason: str = "completed") -> dict:
    """Close every OPEN replica of many local ids with ONE platform read.

    The OPEN records are fetched once and reused through ``_replica_summary`` —
    the same truth function the single-id path uses. A configured but unreadable
    platform still fails closed for every id; it is never treated as empty.
    §B1: the required/best-effort split is resolved once and passed down, so an
    intake mirror failure is `best_effort` debt instead of a hard failure.
    """
    configured = configured_platforms()
    required, optional = _issue_write_targets({})
    records = list_open_issue_records(configured or None)
    detected = {handler.name for handler in _handlers()}
    # A missing handler only blocks the platforms that are actually required;
    # an unreadable intake mirror is debt, not a retirement blocker.
    missing = [p for p in required if p not in detected]
    results: dict[str, dict] = {}
    for local_id in local_ids:
        if missing:
            summary = {"ok": False, "degraded": [
                {"platform": p, "error": "configured but handler unavailable"}
                for p in missing]}
        else:
            summary = _replica_summary(records, local_id, kind)
        results[local_id] = _close_from_truth(summary, {}, close_reason,
                                              required=required, optional=optional)
    return results


def _close_local_ids_exit_code(results: object) -> int:
    """Aggregate per-id 0/3/1 into one exit code (0 all, 3 mixed, 1 all failed)."""
    if not isinstance(results, dict) or not results:
        return 0
    codes = [_close_local_id_exit_code(v) for v in results.values()]
    if all(code == 0 for code in codes):
        return 0
    return 3 if any(code == 0 for code in codes) else 1


def set_assignee(platform: str, issue_number: str, login: str) -> tuple[bool, str]:
    """Assign on the claim set only: an intake mirror is never a claim holder."""
    if platform not in _claim_platforms():
        return False, (f"platform {platform} is not in the claim set "
                       f"({', '.join(_claim_platforms())}); assignee is primary-only")
    h = _handler_for(platform)
    return h.set_assignee(issue_number, login) if h else (False, f"Unknown platform: {platform}")

def check_and_claim_assignee(platform: str, issue_number: str, my_login: str) -> tuple[bool, str]:
    """Read/claim an assignee, primary-first (intake is observation only).

    raw-20261212T045433Z §B3/B4: pulling a raw used to walk every readable
    replica and write an assignee there, so an intake mirror could veto the
    worktree with "already assigned to". Blocking facts come from the claim set.
    """
    if platform not in _claim_platforms():
        return True, f"{platform} is not a claim platform; assignee untouched (observation only)"
    current = get_assignees(platform, issue_number)
    if current:
        others = [a for a in current if a != my_login]
        if others:
            return False, f"Issue #{issue_number} on {platform} already assigned to {', '.join(others)}"
        return True, f"Already assigned to {my_login}"
    return set_assignee(platform, issue_number, my_login)

# ── PR ──

def fetch_pr(platform: str, pr_number: str) -> dict:
    """Read one PR through the configured platform handler (raw-20261211T055438Z)."""
    h = _handler_for(platform)
    if h is None:
        return {"status": "error", "error": f"Unknown/unavailable platform: {platform}"}
    return h.fetch_pr(str(pr_number))


def create_pr(branch: str, base: str = "develop", title: str = "", body: str = "") -> dict:
    """Create the PR on the claim set: primary only when roles are configured.

    raw-20261212T045433Z §B2: iterating every available handler opened a PR on
    the intake mirror too, making intake a PR/doing fact source.
    """
    results = {}
    for platform in _claim_platforms():
        handler = _handler_for(platform)
        results[platform] = (_safe(handler.create_pr, branch, base, title, body)
                             if handler else {"status": "error", "error": _unavailable_error(platform)})
    return results


def pr_create_with_claim(raw_key: str, branch: str, base: str, title: str, body: str,
                         claim: bool = True) -> dict:
    """Create a PR and coordinate who holds the `doing` claim across devices.

    Returns {"decision": "acquired"|"claimed"|"degraded", "pr": {...}}:
      acquired  — this PR holds the doing label after confirm (unique holder)
      claimed   — this PR does NOT hold doing (another holder or claim didn't stick)
      degraded  — confirm read failed (debt, not fact)

    Gitee writes `labels` atomically at create time; GitHub has no create-time
    label and instead adds it right after creation. A post-create confirm read
    is the cross-platform fallback and is never skipped (raw-20261208T073734Z).

    §B2: the PR and its `doing` label live on the claim set (primary when roles
    are configured). Taking `configured_platforms()[0]` used configuration
    *order* as authority, so a repo configured `github,gitee` with primary
    `gitee` created the PR — and the claim — on the intake mirror.
    """
    platforms = _claim_platforms()
    if not platforms:
        return {"decision": "degraded", "reason": "no configured platform"}
    handler = _handler_for(platforms[0])
    if not handler:
        return {"decision": "degraded", "reason": "handler unavailable", "raw_key": raw_key}

    # A handler declares whether it can carry labels at PR-create time; a
    # platform-name test here would silently mis-handle any new handler.
    if claim and getattr(handler, "pr_create_labels", False):
        pr = handler.create_pr(branch, base, title, body, labels=DOING_LABEL)
    else:
        pr = handler.create_pr(branch, base, title, body)
        if claim and pr.get("status") == "created" and pr.get("number"):
            handler.add_label(pr["number"], DOING_LABEL)

    if pr.get("status") != "created":
        return {"decision": "degraded", "pr": pr}

    try:
        labels = handler.pr_labels(pr.get("number", ""))
    except Exception:
        labels = None
    if labels is None:
        return {"decision": "degraded", "pr": pr}

    if DOING_LABEL in [str(x).lower() for x in labels]:
        return {"decision": "acquired", "pr": pr}
    return {"decision": "claimed", "pr": pr}


def extract_raw_key(branch: str):
    """Extract the stable raw-<key> timestamp from a worktree branch name.

    freely forces fix/feature branches to embed the raw key (fix/raw-<key>-<slug>).
    The key is the stable identity; the slug is a variable (raw-20261209T023737Z).
    """
    import re as _re
    m = _re.search(r"raw-(\d{8}T\d{6}Z)", branch or "")
    return m.group(1) if m else None


def _list_prs_for_handler(handler, state: str = "all"):
    """Return all PRs on a platform handler across states (open/merged/closed).

    Reuses the handler's own repo detection / API client / auth env instead of
    re-implementing platform I/O. Raises on read failure so callers fail closed.
    """
    name = getattr(handler, "name", "")
    if name == "github":
        repo = handler._repo()
        if not repo:
            raise RuntimeError("github: repo unresolved")
        r = run_text(
            ["gh", "pr", "list", "--repo", repo, "--state", state, "--limit", "300",
             "--json", "number,state,headRefName,headRefOid,url,mergedAt,title"],
            capture_output=True, text=True, env=_plain_cli_env(),
        )
        if r.returncode != 0:
            raise RuntimeError((r.stderr or "gh pr list failed").strip()[:300])
        data = json.loads(r.stdout or "[]")
        out = []
        for p in data:
            st = str(p.get("state", "")).lower()
            out.append({
                "platform": "github",
                "number": str(p.get("number", "")),
                "state": st,
                "head_ref": p.get("headRefName", "") or "",
                "head_sha": p.get("headRefOid", "") or "",
                "url": p.get("url", "") or "",
                "merged": st == "merged" or bool(p.get("mergedAt")),
                "title": p.get("title", "") or "",
            })
        return out
    if name == "gitee":
        out = []
        for page in range(1, 6):
            _, pulls = handler._api("GET", "/pulls",
                                    {"state": state, "per_page": "100", "page": str(page)})
            if not pulls:
                break
            for p in pulls:
                h = p.get("head") or {}
                st = str(p.get("state", "")).lower()
                out.append({
                    "platform": "gitee",
                    "number": str(p.get("number", "")),
                    "state": st,
                    "head_ref": h.get("ref", "") or "",
                    "head_sha": h.get("sha", "") or "",
                    "url": p.get("html_url", "") or "",
                    "merged": st == "merged" or bool(p.get("merged_at")),
                    "title": p.get("title", "") or "",
                })
            if len(pulls) < 100:
                break
        return out
    raise RuntimeError("list_prs unsupported for platform %r" % (name,))


def find_prs_by_raw_key(raw_key: str, platforms=None):
    """Query PRs (state=all) for this raw key, authoritative set only.

    Returns {"ok", "error", "matches", "platform_health", "observed"}.

    §B3/B5 (IL292B): a cross-platform duplicate judgment must use the
    authoritative set only. With roles configured that is the primary; intake
    matches are returned under ``observed`` so they are visible without ever
    satisfying a gate or blocking a merge. A read failure on an authoritative
    platform sets ok=False (unknown/debt); it is never "no PR".
    """
    configured = platforms if platforms is not None else configured_platforms()
    roles = resolve_roles(configured, role_env_with_config())
    authoritative = [roles.primary] if roles.primary else list(configured)
    observe_only = [p for p in configured if p not in authoritative]
    matches = []
    observed = []
    health = {}
    errors = []
    needle = "raw-%s" % raw_key
    for platform in authoritative + observe_only:
        handler = _handler_for(platform)
        if handler is None:
            health[platform] = {"ok": False, "error": "no handler"}
            if platform in authoritative:
                errors.append("%s: no handler" % platform)
            continue
        try:
            prs = _list_prs_for_handler(handler, "all")
            health[platform] = {"ok": True, "error": ""}
            bucket = matches if platform in authoritative else observed
            for pr in prs:
                if needle in (pr.get("head_ref") or ""):
                    # raw-20261211T141830Z: tag the match with its platform so
                    # callers (pr-merge close-pr) can pick the right PR number.
                    bucket.append({**pr, "platform": platform})
        except Exception as exc:
            health[platform] = {"ok": False, "error": str(exc)[:300]}
            if platform in authoritative:
                errors.append("%s: %s" % (platform, str(exc)[:200]))
    return {"ok": not errors, "error": "; ".join(errors),
            "matches": matches, "observed": observed,
            "authoritative": authoritative, "platform_health": health}


def pr_open_check(branch: str, platforms=None, lister=None) -> dict:
    """Return the OPEN-PR gate result for ``branch``.

    §B3/B5 (IL1ZCB): the gate fact comes from the authoritative set only — the
    configured primary. Any other configured platform is still read so a
    replica is visible under ``observed``, but it can never satisfy the gate.
    ``lister`` is injectable for offline tests and must accept a platform name
    and return a list of PR dicts with ``head_ref``, ``state``, ``number`` and
    ``url`` keys. A read failure is recorded in ``health``/``error`` and is
    never reported as "no PR" (fail-closed).
    """
    configured = platforms if platforms is not None else configured_platforms()
    roles = resolve_roles(configured, role_env_with_config())
    authoritative = [roles.primary] if roles.primary else list(configured)
    ordered: list[str] = list(authoritative)
    for platform in configured:
        if platform not in ordered:
            ordered.append(platform)

    def default_lister(platform):
        handler = _handler_for(platform)
        if handler is None:
            raise RuntimeError("%s: no handler" % platform)
        return _list_prs_for_handler(handler, "open")

    read = lister or default_lister
    matches: list[dict] = []
    health: dict[str, dict] = {}
    errors: list[str] = []
    for platform in ordered:
        try:
            prs = read(platform)
            health[platform] = {"ok": True, "error": ""}
        except Exception as exc:
            health[platform] = {"ok": False, "error": str(exc)[:200]}
            errors.append("%s: %s" % (platform, str(exc)[:200]))
            continue
        for pr in prs or []:
            head = str(pr.get("head_ref") or "")
            state = str(pr.get("state") or "").lower()
            if head == branch and state == "open":
                matches.append({
                    "platform": platform,
                    "number": str(pr.get("number") or ""),
                    "url": str(pr.get("url") or ""),
                    "state": "open",
                })
    # `matches` stays observation-complete; only `blocking` (authoritative
    # platforms) can satisfy the gate (IL1ZCB: intake must never do so).
    blocking = [m for m in matches if m["platform"] in authoritative]
    return {"found": bool(blocking), "matches": matches, "blocking": blocking,
            "authoritative": authoritative, "health": health, "error": "; ".join(errors)}


def existing_pr_gate(branch: str, local_head: str, platforms=None,
                     is_ancestor=None, finder=None):
    """Check A: block pr-create when the same raw key already has a foreign PR.

    decision: "proceed" (no match / all mine) | "block" (foreign PR) |
    "unknown" (platform read failed or ownership undeterminable -> fail-closed).
    """
    from pr_lifecycle import assess_existing_prs, render_existing_pr_guidance
    raw_key = extract_raw_key(branch)
    if not raw_key:
        return {"decision": "proceed", "reason": "no_raw_key", "matches": []}
    if is_ancestor is None:
        def is_ancestor(left, right):
            return run_text(
                ["git", "merge-base", "--is-ancestor", left, right],
                capture_output=True,
            ).returncode == 0
    read = (finder or find_prs_by_raw_key)(raw_key, platforms)
    if not read.get("ok"):
        return {
            "decision": "unknown",
            "raw_key": raw_key,
            "error": read.get("error", "platform read failed"),
            "platform_health": read.get("platform_health", {}),
            "matches": read.get("matches", []),
        }
    assessment = assess_existing_prs(local_head, read.get("matches", []), is_ancestor)
    decision = assessment["decision"]
    result = {
        "decision": decision,
        "raw_key": raw_key,
        "matches": assessment["others"] if decision == "block" else read.get("matches", []),
        "assessment": assessment,
    }
    if decision == "block":
        result["guidance"] = render_existing_pr_guidance(raw_key, assessment["others"])
    return result


# ── CI role consumer (raw-20261212T045433Z §D) ──

CI_GATE_CHECK = "governance/pr-merge-guard"


def _normalized_check_state(row: dict) -> str:
    """Collapse the two platform shapes into one: success/failure/pending/skipped.

    GitHub's `pr checks` reports ``state`` (SUCCESS…), REST check-runs report
    ``status`` + ``conclusion``. Consumers must not branch on the shape.
    """
    status = str(row.get("status") or "").strip().lower()
    conclusion = str(row.get("conclusion") or "").strip().lower()
    if not conclusion:
        conclusion = str(row.get("state") or "").strip().lower()
    if conclusion == "success":
        return "success"
    if conclusion in ("failure", "timed_out", "cancelled", "action_required", "error"):
        return "failure"
    if conclusion in ("skipped", "neutral"):
        return "skipped"
    if status and status != "completed":
        return "pending"
    return "pending"


def _checks_for_platform(platform: str, *, pr_number: str = "",
                         head_sha: str = "") -> Optional[list[dict]]:
    handler = _handler_for(platform)
    if handler is None:
        return None
    if pr_number:
        rows = handler.list_ci_checks(str(pr_number))
    elif head_sha and hasattr(handler, "list_check_runs"):
        rows = handler.list_check_runs(str(head_sha))
    else:
        return None
    if rows is None:
        return None
    return [{"name": str(row.get("name") or ""),
             "state": _normalized_check_state(row),
             "link": str(row.get("link") or "")} for row in rows]


def _verdict(checks: list[dict]) -> str:
    if not checks:
        return "empty"
    if any(c["state"] == "failure" for c in checks):
        return "fail"
    if any(c["state"] == "pending" for c in checks):
        return "pending"
    return "pass"


def ci_checks_for_roles(branch: str = "", pr_number: str = "", head_sha: str = "",
                        max_wait: int = 0, interval: int = 15) -> dict:
    """CI state read ONLY from the code/CI platform, honouring ``ci_required``.

    Two facts this replaces (raw-20261212T045433Z §D):

    * ``FREELY_CI_PLATFORM`` was parsed but never consumed, so a repository
      whose CI runs on one platform asked the other and got a false "no CI".
    * ``FREELY_CI_REQUIRED`` was parsed but never consumed either: 1 and 0
      behaved identically, so "CI must be green" was a comment, not a gate.

    Behaviour:
      * no CI role configured      -> ``not_applicable`` (legacy unchanged)
      * ``ci_required`` false       -> ``evidence_only`` (records, never blocks)
      * ``ci_required`` true        -> bounded wait up to ``max_wait`` seconds,
        then ``pass`` / ``fail`` / ``timeout`` / ``unknown``. A read failure is
        ``unknown`` + debt, never a silent pass.
    """
    snapshot = roles_snapshot()
    ci_platform = snapshot["ci"]
    required = bool(snapshot["ci_required"])
    waited = 0
    if not ci_platform:
        return {
            "role_based": snapshot["role_based"],
            "ci_platform": None,
            "ci_required": required,
            "decision": "not_applicable",
            "verdict": "not_applicable",
            "checks": {},
            "debt": [],
            "evidence": {
                "reason": "no FREELY_CI_PLATFORM configured; legacy behaviour unchanged",
                "branch": branch,
            },
            "waited": 0,
            "max_wait": max(0, int(max_wait)),
        }

    targets = [ci_platform]
    interval = max(1, int(interval))
    max_wait = max(0, int(max_wait))
    deadline = time.monotonic() + max_wait
    checks: dict[str, list[dict] | None] = {}
    verdict = "unknown"
    while True:
        checks = {platform: _checks_for_platform(platform, pr_number=pr_number,
                                                 head_sha=head_sha)
                  for platform in targets}
        if any(value is None for value in checks.values()):
            verdict = "unknown"
            break
        verdict = _verdict([c for rows in checks.values() for c in (rows or [])])
        if required and verdict in ("pending", "empty") and time.monotonic() < deadline:
            time.sleep(min(interval, max(0.0, deadline - time.monotonic())))
            waited = max_wait - max(0, int(deadline - time.monotonic()))
            continue
        break

    debt: list[dict] = []
    if required:
        if verdict == "fail":
            debt.append({"scope": "ci", "code": "ci_failed",
                         "detail": f"check-runs not green on {ci_platform}"})
        elif verdict in ("pending", "empty"):
            debt.append({"scope": "ci", "code": "ci_timeout",
                         "detail": f"no green check-run on {ci_platform} within {max_wait}s"})
        elif verdict == "unknown":
            debt.append({"scope": "ci", "code": "ci_unreadable",
                         "detail": f"cannot read check-runs on {ci_platform}"})
        decision = {"pass": "pass", "fail": "fail"}.get(verdict, verdict)
        if verdict in ("pending", "empty"):
            decision = "timeout"
    else:
        decision = "evidence_only"

    return {
        "role_based": snapshot["role_based"],
        "ci_platform": ci_platform,
        "ci_required": required,
        "decision": decision,
        "verdict": verdict,
        "checks": checks,
        "debt": debt,
        "evidence": {"branch": branch, "pr_number": pr_number, "head_sha": head_sha},
        "waited": waited,
        "max_wait": max_wait,
    }


def complete_governance_check(head_sha: str,
                              name: str = CI_GATE_CHECK) -> dict:
    """Mark the CI-created governance check as success — after finding it.

    Fail-closed by construction: the id must come from the platform, so a
    repository whose CI never ran cannot get a green stamp from this call
    (raw-20261124T054145Z).
    """
    snapshot = roles_snapshot()
    platform = snapshot["primary"]
    if not platform:
        return {"status": "error", "error": "no primary platform configured"}
    handler = _handler_for(platform)
    if handler is None:
        return {"status": "error", "error": _unavailable_error(platform)}
    read_runs = getattr(handler, "list_check_runs", None)
    complete = getattr(handler, "complete_check_run", None)
    if not callable(read_runs) or not callable(complete):
        return {"status": "not_supported", "platform": platform,
                "error": f"{platform} has no check-run channel"}
    runs = read_runs(str(head_sha))
    if runs is None:
        return {"status": "error", "platform": platform,
                "error": "cannot read check-runs (unknown, not absent)"}
    found = [run for run in runs if str(run.get("name") or "") == name]
    if not found:
        return {"status": "error", "platform": platform,
                "error": f"no {name} check on {head_sha}; CI must create it first "
                         f"(refusing to self-issue success)"}
    outcome = complete(str(found[0].get("id") or ""),
                       "Governance gates passed",
                       "All pr-merge-guarded governance gates passed.")
    return {"platform": platform, "check_run": str(found[0].get("id") or ""), **outcome}


def guarded_pr_update(
    branch: str, base: str = "develop", title: str = "", body: str = ""
) -> dict:
    from pr_lifecycle import (aggregate_results, classify_branch,
                              plan_platform_updates, recovery_for_plan)

    all_configured = configured_platforms()
    roles = resolve_roles(all_configured, role_env_with_config())
    platforms = [roles.primary] if roles.primary else all_configured
    detected = detected_git_remote_platforms()
    # A known intake/CI platform may exist as a git remote without receiving
    # code; it must not fail-closed the primary-only distribution path.
    non_code = set(roles.intake) | ({roles.ci} if roles.ci else set())
    missing = [p for p in detected if p not in platforms and p not in non_code]
    if missing:
        return {
            "success": False,
            "stage": "configured_platforms",
            "error": (
                "configured platforms %s omit platform(s) present in git remotes: %s; "
                "refresh .freely/config.toml (FREELY_REPO_PLATFORMS)" % (platforms, missing)
            ),
            "platforms": {},
            "detected_platforms": detected,
        }
    local = run_text(
        ["git", "rev-parse", branch], capture_output=True, text=True
    )
    if local.returncode != 0:
        return {"success": False, "error": local.stderr.strip()[:300], "platforms": {}}
    local_head = local.stdout.strip()
    observations = {}

    def is_ancestor(left, right):
        return run_text(
            ["git", "merge-base", "--is-ancestor", left, right],
            capture_output=True,
        ).returncode == 0

    # --- Check A (raw-20261209T023737Z): existing PR by raw key, before any push ---
    _raw_key = extract_raw_key(branch)
    _existing_gate = {"decision": "proceed"}
    if _raw_key:
        _existing_gate = existing_pr_gate(branch, local_head, platforms, is_ancestor)
        if _existing_gate.get("decision") == "block":
            return {
                "success": False,
                "stage": "existing_pr_check",
                "decision": "block",
                "raw_key": _raw_key,
                "existing_prs": _existing_gate.get("matches", []),
                "guidance": _existing_gate.get("guidance", ""),
            }
        if _existing_gate.get("decision") == "unknown":
            return {
                "success": False,
                "stage": "existing_pr_check",
                "decision": "unknown",
                "raw_key": _raw_key,
                "error": _existing_gate.get("error", "platform read failed"),
                "recovery": "平台读取失败按 unknown/debt fail-closed；恢复网络/认证后重试。",
            }

    for platform in platforms:
        handler = _handler_for(platform)
        if not handler:
            observations[platform] = {"branch_state": "unsupported"}
            continue
        try:
            remote_head = handler.fetch_branch_head(branch)
            observations[platform] = {
                "branch_state": classify_branch(local_head, remote_head, is_ancestor),
                "local_head": local_head,
                "remote_head": remote_head or "",
                "remote": handler.remote_name(),
            }
        except Exception as exc:
            observations[platform] = {
                "branch_state": "error",
                "error": str(exc)[:300],
            }

    plan = plan_platform_updates(
        configured_platforms=platforms, observations=observations,
        # raw-20261211T144856Z: intake platforms (e.g. read-only github) are
        # observation-only; only the primary code platform may gate or be pushed.
        primary_platform=roles.primary, intake_platforms=roles.intake,
    )
    if not plan["safe_to_execute"]:
        # Check B (raw-20261209T023737Z): when a same-key foreign PR exists, the
        # fail-closed recovery is the same disposal guidance, not a generic sync hint.
        _recovery = recovery_for_plan(plan)
        if _existing_gate.get("decision") == "block" and _existing_gate.get("guidance"):
            _recovery = _existing_gate["guidance"]
        return {
            "success": False,
            "stage": "plan",
            "plan": plan,
            "recovery": _recovery,
        }

    results = {}
    for item in plan["actions"]:
        platform = item["platform"]
        result = dict(observations[platform])
        handler, handler_error = _ensure_handler(platform)
        if handler is None:
            result.update({"branch_state": "unsupported", "pr_state": "error", **handler_error})
            results[platform] = result
            continue
        if item["action"] == "push_then_ensure_pr":
            pushed = handler.push_branch(branch)
            if pushed.get("status") != "pushed":
                result.update({"branch_state": "error", "pr_state": "error", "push": pushed})
                results[platform] = result
                continue
            try:
                remote_head = handler.fetch_branch_head(branch)
            except Exception as exc:
                result.update({"branch_state": "error", "pr_state": "error", "error": str(exc)[:300]})
                results[platform] = result
                continue
            result["branch_state"] = classify_branch(local_head, remote_head, is_ancestor)
            result["remote_head"] = remote_head or ""
            result["push"] = pushed
        pr = _safe(handler.ensure_pr, branch, base, title, body)
        result["pr_state"] = pr.get("status", "error")
        result["pr"] = pr
        results[platform] = result

    aggregate = aggregate_results(
        platforms, results,
        primary_platform=roles.primary, intake_platforms=roles.intake,
    )
    aggregate["stage"] = "complete"
    return aggregate

def merge_pr(platform: str, pr_number: str) -> dict:
    h = _handler_for(platform)
    return h.merge_pr(pr_number) if h else {"status": "error", "error": f"unknown: {platform}"}

def close_pr(platform: str, pr_number: str) -> dict:
    h = _handler_for(platform)
    return h.close_pr(pr_number) if h else {"status": "error", "error": f"unknown: {platform}"}

# ── Discussion ──

def create_discussion(session_id: str, title: str, body: str = "") -> dict[str, dict]:
    """Create a discussion on the claim set only (never on an intake mirror).

    §B2: the platform that supports discussions is declared by the handler
    (`supports_discussions`), not by a platform-name comparison in this layer.
    """
    results = {}
    for platform in _claim_platforms():
        h = _handler_for(platform)
        if h is None:
            results[platform] = {"status": "error", "error": _unavailable_error(platform)}
            continue
        if not getattr(h, "supports_discussions", False):
            results[h.name] = {"status": "skipped", "reason": "平台不支持 Discussions"}
            continue
        try:
            repo = h.detect_repo()
            owner, name = repo.split("/") if "/" in repo else ("", "")
            gh_id = run_text(["gh", "api", f"repos/{repo}", "--jq", ".node_id"],
                                   capture_output=True, text=True).stdout.strip()
            run_text(["gh", "api", "graphql", "-f",
                f"query={{repository(owner:\"{owner}\",name:\"{name}\")"
                f"{{createDiscussion(input:{{repositoryId:\"{gh_id}\","
                f"categoryId:\"DIC_kwDOORxFVs4ClJqg\",title:\"{title}\","
                f"body:\"{body}\"}}){{discussion{{id number}}}}}}}}"],
                capture_output=True, text=True)
            results[h.name] = {"status": "created"}
        except Exception as e:
            results[h.name] = {"status": "error", "error": str(e)[:200]}
    return results

def close_discussion(session_id: str, platform_ids: dict) -> dict[str, dict]:
    results = {}
    for platform in _claim_platforms():
        h = _handler_for(platform)
        if h is None or not getattr(h, "supports_discussions", False):
            continue
        info = platform_ids.get(h.name, {})
        disc_id = info.get("discussion_id", "") if isinstance(info, dict) else info
        if disc_id: results[h.name] = {"status": "closed"}
    return results

# ── Comment via local issue (multi-platform) ──

def _comment_via_local_issue(local_id: str, comment_body: str) -> dict[str, dict]:
    """Comment through the local mapping, on the write targets only.

    §B2: the old loop added the comment to every handler that had an id, so an
    intake mirror received authoritative comments. Targets now come from the
    single write resolver; mirror failures are `best_effort` debt.
    """
    raw_key = local_id[4:] if local_id.startswith("raw-") else local_id
    project_root = Path(os.environ.get("FREELY_PROJECT_ROOT", os.getcwd()))
    issue_file = project_root / "docs" / "B1-docs" / f"raw-{raw_key}" / "issue.md"
    platform_ids = {}
    if issue_file.exists():
        text = issue_file.read_text(encoding="utf-8")
        for h in _handlers():
            m = re.search(rf"{h.name}:\s*\n\s*issue_id:\s*'?([^'\n]+)'?", text)
            if m: platform_ids[h.name] = m.group(1)
    if platform_ids:
        required, optional = _issue_write_targets({p: {"issue_id": v} for p, v in platform_ids.items()})
    else:
        found = search_raw_issue(raw_key)
        platform_ids = {p: i.get("issue_number", "") for p, i in found.items()}
        required, optional = _issue_write_targets({p: {"issue_id": v} for p, v in platform_ids.items() if v})
    if not platform_ids: return {"error": "no platform issue found for " + local_id}
    results = {}
    for platform in list(required) + list(optional):
        best_effort = platform in optional
        num = platform_ids.get(platform, "")
        if not num or num == "?":
            result = {"status": "error", "error": f"no issue_id for {platform}"}
            results[platform] = {**result, "best_effort": True} if best_effort else result
            continue
        h = _handler_for(platform)
        if h is None:
            result = {"status": "error", "error": _unavailable_error(platform)}
            results[platform] = {**result, "best_effort": True} if best_effort else result
            continue
        result = _safe(h.add_comment, str(num), comment_body)
        results[platform] = {**result, "best_effort": True} if best_effort else result
    return results

def delete_comment(local_id: str, platform: str, comment_id: str) -> dict:
    """Delete one comment from a mapped platform issue (#4740).

    The platform must be explicit and the local document/platform mapping must
    resolve to that platform's issue before any write happens. No implicit
    platform narrowing and no caller-side gh/curl.
    """
    comment_id = str(comment_id or "").strip()
    if not comment_id or not comment_id.isdigit():
        return {"status": "error", "error": "comment_id must be a numeric platform comment id"}
    if platform not in configured_platforms():
        return {"status": "error", "error": f"platform not configured: {platform}"}
    raw_key = local_id[4:] if local_id.startswith("raw-") else local_id
    project_root = Path(os.environ.get("FREELY_PROJECT_ROOT", os.getcwd()))
    issue_file = project_root / "docs" / "B1-docs" / f"raw-{raw_key}" / "issue.md"
    issue_id = ""
    if issue_file.exists():
        text = issue_file.read_text(encoding="utf-8")
        m = re.search(rf"{platform}:\s*\n\s*issue_id:\s*'?([^'\n]+)'?", text)
        if m:
            issue_id = m.group(1).strip()
    if not issue_id:
        found = search_raw_issue(raw_key).get(platform, {})
        issue_id = str(found.get("issue_number", "") or "").strip()
    if not issue_id or issue_id == "?":
        return {"status": "error", "error": f"no {platform} issue_id mapped for {local_id}"}
    # §B2: an explicit delete is a write. It may target the primary, or an
    # existing intake mirror as best-effort — never a platform outside the
    # write targets.
    required, optional = _issue_write_targets({platform: {"issue_id": issue_id}})
    if platform not in list(required) + list(optional):
        return {"status": "error", "error": f"platform {platform} is not a write target"}
    handler = _handler_for(platform)
    if not handler:
        return {"status": "error", "error": f"platform handler unavailable: {platform}"}
    result = _safe(handler.delete_comment, issue_id, comment_id)
    return {**result, "best_effort": True} if platform in optional else result


# ── Issue state resolution ──

def _resolve_issue_state(local_id: str) -> str:
    """Resolve the raw's platform state, primary-first.

    §B3: state is a blocking fact, so the authoritative platform decides. An
    unmapped/unreadable primary degrades to the other replicas as an explicit
    fallback rather than silently letting an intake mirror decide.
    """
    raw_key = local_id[4:] if local_id.startswith("raw-") else local_id
    project_root = Path(os.environ.get("FREELY_PROJECT_ROOT", os.getcwd()))
    issue_file = project_root / "docs" / "B1-docs" / f"raw-{raw_key}" / "issue.md"
    platform_ids = {}
    if issue_file.exists():
        text = issue_file.read_text(encoding="utf-8")
        for h in _handlers():
            m = re.search(rf"{h.name}:\s*\n\s*issue_id:\s*'?([^'\n]+)'?", text)
            if m: platform_ids[h.name] = m.group(1)
    if not platform_ids:
        found = search_raw_issue(raw_key)
        for plat in _primary_first_order(list(found)):
            platform_ids[plat] = found.get(plat, {}).get("issue_number", "")
    if not platform_ids: return "unknown"
    order = _primary_first_order(list(platform_ids))
    claim = _claim_platforms()
    authoritative = [p for p in order if p in claim]
    for plat in order:
        num = platform_ids.get(plat)
        h = _handler_for(plat)
        if not num or h is None:
            continue
        state = h.get_issue_state(str(num))
        if state is None:
            continue
        if state.lower() != "closed":
            return "open"
        if plat in authoritative:
            # Authoritative platform is CLOSED: that is the fact.
            return "closed"
    return "closed"

# ── pull_raw_issue ──

def severity_from_replicas(readable: dict[str, dict]) -> tuple[Optional[str], list[str]]:
    """Resolve the one authoritative severity from platform labels (#4231).

    `freely feedback --severity` writes the priority into BOTH the raw
    frontmatter and a `severity/Pn` label on every platform. Materialization
    used to drop it, so the local read view fell back to P2 while the platforms
    still showed P0/P1.

    Two different *explicit* values are a hard conflict: guessing one would
    hide a real replica divergence, so the caller must fail closed. A platform
    with no severity label is reported as a warning but does not block — legacy
    and partial replicas legitimately lack it (R16.5 / R59).
    """
    values: dict[str, set[str]] = {}
    for platform, info in readable.items():
        found: set[str] = set()
        for label in info.get("labels") or []:
            name = str(label).strip().lower()
            if name.startswith("severity/"):
                value = name.split("/", 1)[1].upper()
                if value in ("P0", "P1", "P2"):
                    found.add(value)
        values[platform] = found
    distinct: set[str] = set().union(*values.values()) if values else set()
    if len(distinct) > 1:
        raise ValueError(f"severity label conflict across platforms: {values}")
    warnings = [f"{platform}: no severity/* label"
                for platform, found in values.items() if not found]
    return (next(iter(distinct)) if distinct else None), warnings


def _parse_machine_body(body: str) -> tuple[dict, str, str]:
    """Parse the machine metadata from a platform body.

    Delegates to the single owner ``issue_create_contract.parse_machine_metadata``
    so both the new invisible ``<!-- freely-raw-meta -->`` comment and legacy
    ``---`` YAML bodies materialize identically (raw-20261205T074157Z).
    """
    contract_path = Path(__file__).resolve().parent / "issue_create_contract.py"
    spec = importlib.util.spec_from_file_location("issue_create_contract", contract_path)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)
    return module.parse_machine_metadata(body)


def pull_raw_issue(raw_key: str, target_dir: Path,
                   preferred_platform: Optional[str] = None) -> Optional[dict]:
    """Materialize a raw issue from the primary platform (primary-first).

    A transient failure on one platform is uncertainty, not absence: when the
    primary is unreadable an explicitly-degraded fallback read is allowed and
    reported as debt. Unreadable platforms are returned as
    ``degraded_platforms`` so the caller can record sync debt and use the
    partial-success exit code. ``preferred_platform`` pins the read source; an
    explicitly requested but unreadable platform is an error (never a silent
    fallback).

    §B3/B4: the default read source is the configured primary — the old default
    was "first readable in config order", so `github,gitee` read the intake
    mirror. Assignee claim writes are restricted to the claim set.
    """
    replicas = discover_raw_replicas(raw_key)
    readable = {p: i for p, i in replicas.items() if i.get("status") == "ok"}
    degraded_reason = [p for p, i in replicas.items() if i.get("status") != "ok"]
    if not readable:
        print(f"FATAL: raw-{raw_key} replicas are unresolved: {replicas}", file=sys.stderr)
        return None

    # Fail-closed against re-materializing a CLOSED raw.  Once every configured
    # replica is CLOSED, the local doc has been deleted (wt-close --force drops
    # the worktree) and re-creating it would silently re-open an abandoned
    # issue.  Reopen explicitly on the platform if that was intended.
    _closed = [str(i.get("state", "")).upper() for i in readable.values()]
    if _closed and all(state == "CLOSED" for state in _closed):
        print(f"FATAL: raw-{raw_key} is CLOSED on every configured platform "
              f"(state={_closed}); refusing to re-materialize. "
              f"To reopen, change the platform issue state first.", file=sys.stderr)
        return None

    claim_platforms = _claim_platforms()
    primary = claim_platforms[0] if claim_platforms else ""
    if preferred_platform:
        if preferred_platform not in readable:
            print(f"FATAL: requested platform '{preferred_platform}' is not readable "
                  f"for raw-{raw_key}; configured={list(replicas)}", file=sys.stderr)
            return None
        platform = preferred_platform
    elif primary and primary in readable:
        platform = primary
    else:
        # Explicit degradation: the primary is unreadable, so fall back to
        # another readable replica and record it as debt (never silent).
        platform = next(iter(readable))
        print(f"[degraded] raw-{raw_key}: primary {primary or '<none>'} unreadable; "
              f"reading {platform} as an explicit debt-carrying fallback", file=sys.stderr)

    import yaml
    yaml.SafeLoader.yaml_implicit_resolvers.pop('tag:yaml.org,2002:timestamp', None)

    my_login = os.environ.get("GIT_AUTHOR_NAME", "") or os.environ.get("USER", "unknown")
    # Assignee is a blocking fact: only the claim set may hold/claim it. An
    # intake mirror is reported as observation and never vetoes the worktree.
    # NB: the loop variable must not be ``platform`` — that name holds the
    # selected read source for the body below, and shadowing it silently read
    # the last claim platform instead of the chosen replica.
    for claim_platform in claim_platforms:
        claim_info = readable.get(claim_platform)
        if claim_info is None:
            continue
        ok, msg = check_and_claim_assignee(claim_platform, claim_info["issue_id"], my_login)
        print(f"[assignee] {claim_platform}: {msg}", file=sys.stderr)
        if not ok and "already assigned to" in msg.lower():
            print(f"FATAL: {msg}", file=sys.stderr)
            return None
        if not ok:
            print(f"WARNING: Cannot claim assignee on {claim_platform}, continuing anyway.", file=sys.stderr)
    for observed_platform in sorted(readable):
        if observed_platform in claim_platforms:
            continue
        print(f"[assignee] {observed_platform}: observation only (not a claim platform)", file=sys.stderr)

    info = readable[platform]
    issue_number = info["issue_id"]
    details = info

    title = info.get("title", "")
    if not (is_canonical_raw_title(title, raw_key)
            or f"raw-{raw_key}" in title
            or f"RAW-{raw_key}" in title):
        # Compatibility branch — KEPT ON PURPOSE. A platform-created or
        # hand-edited title may not declare a canonical identity. Deriving the
        # platform's own key from created_at is a *diagnostic* signal only:
        # the caller-supplied raw_key stays the single source of local truth,
        # so neither raw_key nor target_dir may be rewritten here.
        created_at = details.get("created_at", "")
        if (suggested := _created_at_to_key(created_at)) and suggested != raw_key:
            print(
                f"[compat] raw-{raw_key}: platform created_at suggests raw-{suggested}; "
                "keeping caller key as local identity",
                file=sys.stderr,
            )
        canonical = canonical_raw_title(raw_key, title)
        for plat, replica in readable.items():
            if replica.get("title", "") == canonical:
                continue
            if _update_issue_title(plat, replica["issue_id"], canonical):
                print(f"[title] {plat}: normalized to {canonical}", file=sys.stderr)
            else:
                print(f"[title] WARNING {plat}: failed to normalize title to {canonical}",
                      file=sys.stderr)

    target_dir.mkdir(parents=True, exist_ok=True)
    # Only readable replicas have an issue_id. Writing an entry for an
    # unreadable one would either KeyError or poison platform_ids with a
    # fabricated identity; _fill_platform_ids / issue-sync fill it later.
    platform_ids = {p: {"issue_id": i["issue_id"], "url": i.get("url", ""), "synced_at": ""}
                    for p, i in readable.items()}
    phase = "proposed"
    for label in details.get("labels", []):
        if label.startswith("phase/"): phase = label.replace("phase/", ""); break

    # A platform phase/* label is a CREATION-TIME snapshot: the platforms never
    # update it when the local raw is absorbed/closed (see canonical_projection
    # in raw_reconciliation.py). Re-materializing must not roll a local terminal
    # state back to "proposed" - that regression forced manual frontmatter
    # surgery before pr-create-guarded (raw-20261113T084851Z).
    existing_file = target_dir / "issue.md"
    existing_terminal = {}
    if existing_file.is_file():
        try:
            old_parts = existing_file.read_text(encoding="utf-8").split("---", 2)
            if len(old_parts) >= 3:
                old_fm = yaml.safe_load(old_parts[1]) or {}
                if str(old_fm.get("phase_state", "")) in ("absorbed", "closed", "dropped"):
                    existing_terminal = old_fm
        except Exception:
            pass
    if existing_terminal:
        phase = existing_terminal["phase_state"]

    # Priority must survive materialization: platform severity/* labels are the
    # authoritative source. A cross-platform conflict is fatal (never guess).
    severity, severity_warnings = severity_from_replicas(readable)
    for warning in severity_warnings:
        print(f"[severity] raw-{raw_key}: {warning}", file=sys.stderr)
    if severity:
        print(f"[severity] raw-{raw_key}: materialized as {severity}", file=sys.stderr)

    import yaml
    yaml.SafeLoader.yaml_implicit_resolvers.pop('tag:yaml.org,2002:timestamp', None)
    body = details.get("body", "")
    payload, _machine_workflow_kind, body = _parse_machine_body(body)

    if str(payload.get("schema_version", "")) == "1":
        lifecycle_dir = _SCRIPTS_DIR / "lifecycle"
        sys.path.insert(0, str(lifecycle_dir))
        from raw_metadata_contract import RAW_METADATA_FIELDS, validate
        fm = {key: payload.get(key) for key in RAW_METADATA_FIELDS}
        fm["local_id"] = f"raw-{raw_key}"
        fm["platform_ids"] = platform_ids
        fm["primary_platform"] = platform
        fm["phase_state"] = phase
        fm["updated_at"] = details.get("updated_at", "") or fm["updated_at"]
        if severity:
            fm["severity"] = severity
        if existing_terminal:
            # Terminal lifecycle facts are owned locally. Keep them verbatim so
            # a pull cannot silently demote an absorbed raw (and so the strict
            # contract still has absorbed_into / platform_state to validate).
            for _key in ("phase_state", "platform_state", "absorbed_into",
                         "canonical_issue_path", "completed_at",
                         "promoted_children", "closeout_note", "source_candidate"):
                if _key in existing_terminal:
                    fm[_key] = existing_terminal[_key]
        validate(fm, require_canonical_file=False)
    else:
        fm = {"local_id": f"raw-{raw_key}", "kind": "raw", "phase_state": phase,
              "platform_ids": platform_ids, "primary_platform": platform,
              "canonical_issue_path": "", "last_synced_comment_at": {}, "hash": "",
              "created_at": details.get("created_at", ""), "updated_at": details.get("updated_at", ""),
              "intake_id": "", "author": "platform", "channel": platform, "session_refs": []}
        if severity:
            fm["severity"] = severity
    fm_str = yaml.dump(fm, default_flow_style=False, allow_unicode=True, sort_keys=False).strip()
    # Materialization must carry an H1: raw-reconciliation-gate derives the
    # LOCAL title from the first '# ' line, and _platform_title()/_issue_title()
    # fall back to the same heading. Without it every first PR of a new raw
    # issue is blocked with content_diverged. The H1 is the human part of the
    # canonical platform title (via the shared contract), and is idempotent:
    # a body that already declares a heading keeps exactly that one.
    if find_local_heading(body) is not None:
        rendered_body = body.strip()
    else:
        heading = local_heading_title(raw_key, title)
        rendered_body = f"# {heading}\n\n{body.strip()}" if body.strip() else f"# {heading}"

    # Platform comments live in a SEPARATE field, not in the issue body. Mirror
    # them into the local document so _comments() in raw_reconciliation sees the
    # same set on both sides. Without this, every pull drops the local
    # `### comment-*` blocks written by promote-finalize and the fail-closed
    # replica gate reports content_diverged, which previously tempted callers
    # to hand-edit the doc back into shape (raw-20261113T084851Z).
    # The meta lines are stripped by _strip_meta(), leaving exactly the remote
    # comment text in the canonical projection.
    for _idx, _comment in enumerate(details.get("comments") or [], 1):
        _text_comment = str(_comment).strip()
        if not _text_comment:
            continue
        if " ".join(_text_comment.split()) in " ".join(rendered_body.split()):
            continue
        rendered_body = (
            rendered_body.rstrip()
            + f"\n\n### comment-platform-{_idx}\n"
            + "- source: platform\n- event: mirrored\n\n"
            + _text_comment + "\n"
        )
    # Platform bodies arrive as CRLF. `write_text` translates `\n` to the OS
    # newline, so writing them verbatim produced `\r\r\n`, and the next
    # read/write round trip turned that into a real extra blank line per line —
    # doubling the local line count until `BODY_MAX_LINES` truncated real
    # content instead of whitespace (raw-20261204T124211Z). Normalise first and
    # let the writer apply the repository's own newline convention.
    rendered_body = rendered_body.replace("\r\n", "\n").replace("\r", "\n")
    (target_dir / "issue.md").write_text(
        f"---\n{fm_str}\n---\n\n{rendered_body}\n", encoding="utf-8"
    )
    return {"path": str(target_dir / "issue.md"), "local_id": f"raw-{raw_key}",
            "platform": platform, "issue_number": issue_number, "platform_ids": platform_ids,
            "degraded_platforms": degraded_reason, "partial": bool(degraded_reason)}

def _created_at_to_key(created_at: str) -> Optional[str]:
    try:
        from datetime import datetime, timezone
        return datetime.fromisoformat(created_at.replace("Z", "+00:00")).strftime("%Y%m%dT%H%M%SZ")
    except Exception: return None

def _update_issue_title(platform: str, issue_number: str, new_title: str) -> bool:
    if h := _handler_for(platform):
        return h.update_issue(issue_number, title=new_title).get("status") == "updated"
    return False

def _safe(fn, *args):
    try: return fn(*args)
    except Exception as e: return {"status": "error", "error": str(e)[:200]}


def _close_exit_code(results: object) -> int:
    """Per-platform close accounting: 0 all closed, 3 partial, 1 nothing closed.

    `create-issue` already distinguishes these three states; close used to collapse
    "closed half of them" into the same exit code as "closed none", which made
    a retry indistinguishable from a first attempt.
    """
    if not isinstance(results, dict) or not results:
        return 1
    statuses = [
        item.get("status") if isinstance(item, dict) else None
        for item in results.values()
        # Best-effort intake writes are debt, not a gate (raw-20261207T072749Z).
        if not (isinstance(item, dict) and item.get("best_effort"))
    ]
    closed = [status for status in statuses if status == "closed"]
    if len(closed) == len(statuses):
        return 0
    return 3 if closed else 1

# Legacy helpers
def _gh(*args, check=True):
    return run_text(["gh", *args], capture_output=True, text=True, check=check)

def _gh_repo():
    for h in _handlers():
        if h.name == "github": return h.detect_repo()
    return ""

def _gitee_repo():
    for h in _handlers():
        if h.name == "gitee": return h.detect_repo()
    return ""

# ══════════════════════════════════════════════
# CLI (unchanged interface)
# ══════════════════════════════════════════════

# GitHub styles a close as `completed` or `not planned`. Only the local
# terminal phase knows which one a replica deserves, so the caller passes it;
# anything else is a caller bug that must fail HERE, before a replica is
# touched — not as an opaque `gh --reason` error on the far side.
_CLOSE_REASONS = frozenset({"completed", "not planned"})


def _close_reason_arg(value: str) -> str:
    reason = (value or "").strip() or "completed"
    if reason not in _CLOSE_REASONS:
        raise SystemExit(
            f"[ERROR] unsupported close reason: {reason!r} "
            f"(expected one of {sorted(_CLOSE_REASONS)})"
        )
    return reason


def _doing_cli_reader(platform: str, target: str, number: str) -> dict:
    """CLI-only label-event reader. Transport failures are returned, never raised."""
    handler = _handler_for(platform)
    if handler is None:
        return {"ok": False, "error": "no_handler"}
    if platform == "gitee":
        suffix = f"/pulls/{number}/operate_logs" if target == "pr" else f"/issues/{number}/operate_logs"
        try:
            _, data = handler._api("GET", suffix)
            return {"ok": True, "events": data if isinstance(data, list) else []}
        except Exception as exc:
            return {"ok": False, "error": str(exc)[:200]}
    # github: timeline events via gh CLI (token never enters our logs)
    import subprocess as _sp
    repo = "chatterzhao/freely"
    suffix = f"pulls/{number}/timelines" if target == "pr" else f"issues/{number}/timelines"
    try:
        proc = _sp.run(["gh", "api", f"repos/{repo}/{suffix}", "--paginate"],
                       capture_output=True, text=True, timeout=90)
        if proc.returncode != 0:
            return {"ok": False, "error": (proc.stderr or "gh api failed").strip()[:200]}
        text = proc.stdout.strip()
        if not text:
            return {"ok": True, "events": []}
        # --paginate emits one JSON array per page
        events = []
        for chunk in text.splitlines():
            if not chunk.strip():
                continue
            try:
                part = json.loads(chunk)
            except Exception:
                continue
            events.extend(part if isinstance(part, list) else [])
        return {"ok": True, "events": events}
    except Exception as exc:
        return {"ok": False, "error": str(exc)[:200]}


def doing_api_cli(argv: list[str]) -> dict:
    """`doing-api <action> --platform <p> --target <issue|pr> --number <n> [--raw-key <k>] [--reason <text>]`."""
    import importlib.util as _ilu
    mod_path = Path(__file__).resolve().parent / "doing_label_api.py"
    spec = _ilu.spec_from_file_location("doing_label_api", mod_path)
    mod = _ilu.module_from_spec(spec)
    spec.loader.exec_module(mod)
    action = argv[0] if argv else ""
    def _flag(name: str, default: str = "") -> str:
        return argv[argv.index(name) + 1] if name in argv and argv.index(name) + 1 < len(argv) else default
    platform = _flag("--platform", "gitee")
    target = _flag("--target", "issue")
    number = _flag("--number", "")
    raw_key = _flag("--raw-key", "")
    reason = _flag("--reason", "")
    if action == "read":
        return mod.read_doing_time(platform, number, target=target, reader=_doing_cli_reader)
    if action in ("claim", "release", "takeover"):
        handler = _handler_for(platform)
        if handler is None:
            return {"ok": False, "error": "no_handler", "platform": platform}
        before = mod.read_doing_time(platform, number, target=target, reader=_doing_cli_reader)
        if action == "release":
            result = _safe(handler.remove_label, number, mod.DOING_LABEL)
        elif action == "claim":
            result = _safe(handler.add_label, number, mod.DOING_LABEL)
        else:
            plan = mod.takeover_plan(before)
            _safe(handler.remove_label, number, mod.DOING_LABEL)
            result = _safe(handler.add_label, number, mod.DOING_LABEL)
            if raw_key:
                audit = mod.audit_takeover(raw_key, {"platform": platform, "target": target,
                                                     "number": number, "reason": reason,
                                                     "before": before, "plan": plan})
                result = {**result, "audit": str(audit)}
        after = mod.read_doing_time(platform, number, target=target, reader=_doing_cli_reader)
        return {"ok": True, "action": action, "platform": platform, "target": target,
                "number": number, "before": before, "after": after, "result": result}
    return {"ok": False, "error": f"unknown action: {action}"}


def doing_since_cli(raw_key: str) -> dict:
    """Produce `doing_since` for merge_lane.classify_pr."""
    import importlib.util as _ilu
    mod_path = Path(__file__).resolve().parent / "doing_label_api.py"
    spec = _ilu.spec_from_file_location("doing_label_api", mod_path)
    mod = _ilu.module_from_spec(spec)
    spec.loader.exec_module(mod)
    status = doing_status(raw_key)
    times = {}
    for platform, observation in (status.get("platforms") or {}).items():
        if not observation.get("doing"):
            continue
        times[platform] = mod.read_doing_time(platform, observation.get("issue_id", ""),
                                              reader=_doing_cli_reader)
    since = mod.doing_since(status, times)
    return {"raw_key": raw_key, "doing_since": since,
            "degraded": status.get("degraded", []), "times": times}


if __name__ == "__main__":
    configure_stdio()
    a = sys.argv
    if len(a) > 1 and a[1] == "search":
        print(json.dumps(search_raw_issue(a[2]) if len(a) > 2 else {}, indent=2))
    elif len(a) > 1 and a[1] == "search-all":
        # B0 broad search: freely platform-adapter search-all <kw> [kw...]
        print(json.dumps(search_all_platform_open_issue(a[2:]), indent=2))
    elif len(a) > 1 and a[1] == "discover-raw":
        print(json.dumps(discover_raw_replicas(a[2]) if len(a) > 2 else {}, indent=2))
    elif len(a) > 1 and a[1] == "fetch":
        print(json.dumps(fetch_issue(a[2], a[3]), indent=2))
    elif len(a) > 1 and a[1] == "fetch-pr":
        print(json.dumps(fetch_pr(a[2], a[3]), indent=2, ensure_ascii=False))
    elif len(a) > 1 and a[1] == "find-prs-by-raw":
        print(json.dumps(find_prs_by_raw_key(a[2]), indent=2, ensure_ascii=False))
    elif len(a) > 1 and a[1] == "remote-name":
        h = _handler_for(a[2]) if len(a) > 2 else None
        print(h.remote_name() if h else "")
    elif len(a) > 1 and a[1] == "close-multi":
        platform_ids = json.loads(a[2]) if len(a) > 2 else {}
        result = close_issue("", platform_ids)
        print(json.dumps(result, indent=2))
        raise SystemExit(_close_exit_code(result))
    elif len(a) > 1 and a[1] == "close-raw":
        raw_key = a[2] if len(a) > 2 else ""
        platform_ids = json.loads(a[3]) if len(a) > 3 else {}
        result = close_issue_by_raw_key(raw_key, platform_ids)
        print(json.dumps(result, indent=2))
        raise SystemExit(_close_exit_code(result))
    elif len(a) > 1 and a[1] == "close-dropped":
        raw_key = a[2] if len(a) > 2 else ""
        platform_ids = json.loads(a[3]) if len(a) > 3 else {}
        comment_body = a[4] if len(a) > 4 else ""
        result = close_dropped(raw_key, platform_ids, comment_body)
        print(json.dumps(result, indent=2))
        raise SystemExit(1 if "_dropped" in result else _close_exit_code(result))
    elif len(a) > 1 and a[1] == "verify-local-id":
        # READ-ONLY gate input. 0 = readable and no OPEN replica,
        # 3 = OPEN replica exists, 1 = a platform could not be read.
        summary = find_open_replicas_by_local_id(a[2] if len(a) > 2 else "",
                                                 a[3] if len(a) > 3 else "linked")
        print(json.dumps(summary, indent=2, ensure_ascii=False))
        if not summary.get("ok"):
            raise SystemExit(1)
        raise SystemExit(3 if summary.get("open_count") else 0)
    elif len(a) > 1 and a[1] == "close-local-id":
        # argv: close-local-id <local_id> <platform_ids-json> [kind] [reason]
        local_id = a[2] if len(a) > 2 else ""
        platform_ids = json.loads(a[3]) if len(a) > 3 else {}
        kind = (a[4] if len(a) > 4 else "") or "linked"
        close_reason = _close_reason_arg(a[5] if len(a) > 5 else "")
        result = close_local_id(local_id, platform_ids, close_reason, kind)
        print(json.dumps(result, indent=2, ensure_ascii=False))
        raise SystemExit(_close_local_id_exit_code(result))
    elif len(a) > 1 and a[1] == "close-local-ids":
        # argv: close-local-ids <ids-json> [kind] [reason]
        local_ids = json.loads(a[2]) if len(a) > 2 else []
        kind = (a[3] if len(a) > 3 else "") or "linked"
        close_reason = _close_reason_arg(a[4] if len(a) > 4 else "")
        result = close_local_ids(local_ids, kind, close_reason)
        print(json.dumps(result, indent=2, ensure_ascii=False))
        raise SystemExit(_close_local_ids_exit_code(result))
    elif len(a) > 1 and a[1] == "close":
        print(json.dumps(close_issue("", a[3]), indent=2))
    elif len(a) > 1 and a[1] == "pull":
        raw_key = a[2]; target = Path(a[3]) if len(a) > 3 else Path(f"docs/B1-docs/raw-{raw_key}")
        preferred = a[4] if len(a) > 4 else ""
        result = pull_raw_issue(raw_key, target, preferred)
        print(json.dumps(result, indent=2, default=str))
        if result is None:
            raise SystemExit(1)
        if result.get("partial"):
            # Distinct from failure (1): materialization succeeded but at
            # least one configured platform could not be read. The caller
            # records sync debt and continues worktree creation.
            raise SystemExit(3)
    elif len(a) > 1 and a[1] == "create-pr":
        print(json.dumps(create_pr(a[2], a[3] if len(a) > 3 else "develop",
                                   a[4] if len(a) > 4 else "", a[5] if len(a) > 5 else ""), indent=2))
    elif len(a) > 1 and a[1] == "guarded-pr-update":
        result = guarded_pr_update(
            a[2], a[3] if len(a) > 3 else "develop",
            a[4] if len(a) > 4 else "", a[5] if len(a) > 5 else "",
        )
        print(json.dumps(result, indent=2))
        raise SystemExit(0 if result.get("success") else 1)
    elif len(a) > 1 and a[1] == "configured-platforms":
        # Read-only view of the single platform config (#4136). Shell callers
        # must use configured platform names, never git remote names.
        print(json.dumps(configured_platforms()))
    elif len(a) > 1 and a[1] == "roles":
        # raw-20261212T045433Z §C: the ONE role payload shells may read.
        print(json.dumps(roles_snapshot(), indent=2, ensure_ascii=False))
    elif len(a) > 1 and a[1] == "code-remotes":
        print(json.dumps(code_remotes(), indent=2, ensure_ascii=False))
    elif len(a) > 1 and a[1] == "detect-repo":
        print(detect_repo_for(a[2] if len(a) > 2 else ""))
    elif len(a) > 1 and a[1] == "find-issue-by-title":
        platform_arg = a[2] if len(a) > 2 else ""
        needle_arg = a[3] if len(a) > 3 else ""
        state_arg = a[4] if len(a) > 4 else "open"
        outcome = find_issue_by_title(platform_arg, needle_arg, state=state_arg)
        print(json.dumps(outcome, indent=2, ensure_ascii=False))
        # 0 = found, 2 = absent (a verdict), 1 = unknown/unavailable (fail-closed).
        raise SystemExit(0 if outcome["status"] == "found"
                         else (2 if outcome["status"] == "absent" else 1))
    elif len(a) > 1 and a[1] == "ci-gate":
        # ci-gate --branch <b> [--pr <n>] [--sha <sha>] [--max-wait <s>]
        opts: dict[str, str] = {}
        i = 2
        while i < len(a):
            key = a[i].lstrip("-")
            opts[key] = a[i + 1] if i + 1 < len(a) else ""
            i += 2
        ci_result = ci_checks_for_roles(
            branch=opts.get("branch", ""),
            pr_number=opts.get("pr", ""),
            head_sha=opts.get("sha", ""),
            max_wait=int(opts.get("max-wait", "0") or 0),
            interval=int(opts.get("interval", "15") or 15),
        )
        print(json.dumps(ci_result, indent=2, ensure_ascii=False))
        raise SystemExit(0 if ci_result["decision"] in ("pass", "evidence_only", "not_applicable") else 1)
    elif len(a) > 1 and a[1] == "governance-check-complete":
        outcome = complete_governance_check(a[2] if len(a) > 2 else "",
                                            a[3] if len(a) > 3 else CI_GATE_CHECK)
        print(json.dumps(outcome, indent=2, ensure_ascii=False))
        raise SystemExit(0 if outcome.get("status") == "completed" else 1)
    elif len(a) > 1 and a[1] == "merge-pr":
        print(json.dumps(merge_pr(a[2], a[3]), indent=2))
    elif len(a) > 1 and a[1] == "close-pr":
        print(json.dumps(close_pr(a[2], a[3]), indent=2))
    elif len(a) > 1 and a[1] == "create-issue":
        result = create_issue(a[2], a[3], a[4] if len(a) > 4 else "", a[5] if len(a) > 5 else "")
        print(json.dumps(result, indent=2))
        # Per-platform accounting: 0 = every configured platform created,
        # 3 = partial (at least one created, at least one failed),
        # 1 = nothing created. A partial success used to surface as a plain
        # failure, which invited a retry that duplicated the created issue.
        created = [p for p, item in (result or {}).items() if item.get("status") == "created"]
        if result and len(created) == len(result):
            raise SystemExit(0)
        raise SystemExit(3 if created else 1)
    elif len(a) > 1 and a[1] == "wt-claim-decision":
        result, code = wt_claim_decision(a[2] if len(a) > 2 else "")
        print(json.dumps(result, indent=2, ensure_ascii=False))
        raise SystemExit(code)
    elif len(a) > 1 and a[1] == "doing-api":
        print(json.dumps(doing_api_cli(a[2:]), indent=2, ensure_ascii=False))
        raise SystemExit(0)
    elif len(a) > 1 and a[1] == "doing-since":
        print(json.dumps(doing_since_cli(a[2] if len(a) > 2 else ""), indent=2, ensure_ascii=False))
        raise SystemExit(0)
    elif len(a) > 1 and a[1] == "doing-status":
        result = doing_status(a[2] if len(a) > 2 else "")
        print(json.dumps(result, indent=2, ensure_ascii=False))
        # read-only: always 0 on success; 1 only on hard error
        raise SystemExit(0 if result.get("platforms") is not None else 1)
    elif len(a) > 1 and a[1] == "doing-handoff":
        # argv: doing-handoff <raw_key> [--to <session>] [--agent <agent>]
        key = a[2] if len(a) > 2 else ""
        to_s = a[4] if len(a) > 4 and a[3] == "--to" else ""
        agent = a[6] if len(a) > 6 and a[5] == "--agent" else ""
        rec = handoff_local_ownership(key, to_session=to_s, to_agent=agent)
        print(json.dumps({"session": to_s, "agent": agent, "record": rec}, indent=2, ensure_ascii=False))
        raise SystemExit(0 if rec else 1)
    elif len(a) > 1 and a[1] == "doing-abandon":
        key = a[2] if len(a) > 2 else ""
        # Decide ownership BEFORE removing the local record, otherwise the
        # release gate would see "no local claim" and refuse (raw-20261209T104357Z).
        is_self, _ownership = claim_ownership_decision(key)
        # also release the platform label so the task returns to the pool
        rel = release_doing(key, human_authorized=is_self)
        ok = abandon_local_ownership(key)
        print(json.dumps({"local_removed": ok, "release": rel}, indent=2, ensure_ascii=False))
        raise SystemExit(0 if not rel.get("failures") else 1)
    elif len(a) > 1 and a[1] == "claim-doing":
        result = claim_doing(a[2] if len(a) > 2 else "")
        print(json.dumps(result, indent=2, ensure_ascii=False))
        raise SystemExit(0 if result.get("acquired") else (3 if result.get("claimed") else 1))
    elif len(a) > 1 and a[1] == "release-doing":
        key = a[2] if len(a) > 2 else ""
        authorized = "--human-authorized" in a
        reason = ""
        if "--reason" in a:
            i = a.index("--reason")
            reason = a[i + 1] if i + 1 < len(a) else ""
        result = release_doing(key, human_authorized=authorized, reason=reason)
        print(json.dumps(result, indent=2, ensure_ascii=False))
        raise SystemExit(0 if not result.get("failures") else 1)
    elif len(a) > 1 and a[1] == "issue-write-one":
        # #4166: single-platform write used by bin/issue-sync and
        # bin/issue-sync-bootstrap so no shell script calls `gh`/`gitee-issue.py`
        # for a write. Argument order:
        #   issue-write-one <platform> <action> <number> <title> <body> <labels>
        # Actions: create | comment | close | update | delete.
        platform = a[2] if len(a) > 2 else ""
        action = a[3] if len(a) > 3 else ""
        number = a[4] if len(a) > 4 else ""
        title = a[5] if len(a) > 5 else ""
        body = a[6] if len(a) > 6 else ""
        labels = a[7] if len(a) > 7 else ""
        # raw-20261212T045433Z §B2: naming a platform must not bypass the role
        # filter. The old `next((h for h in _handlers() if h.name == platform))`
        # let any caller write straight to an intake mirror — including
        # `create`, which intake must never do.
        required, optional = _issue_write_targets({platform: {"issue_id": number or ""}})
        # An EMPTY target set means "no platform configuration to judge by"
        # (bare checkout, fixture tree): the explicit platform stands. A
        # configured repository always yields at least one target, so a named
        # intake mirror is still refused there.
        allowed = list(required) + list(optional)
        if allowed and platform not in allowed:
            print(json.dumps({"status": "error",
                              "error": f"platform {platform} is not a write target; "
                                       f"required={list(required)} best_effort={list(optional)}"}))
            raise SystemExit(1)
        handler = next((h for h in _handlers() if h.name == platform), None)
        if handler is None:
            print(json.dumps({"status": "error", "error": f"unknown platform: {platform}"}))
            raise SystemExit(1)
        try:
            if action == "create":
                result = handler.create_issue(title, body, labels)
            elif action == "comment":
                result = handler.add_comment(number, body)
            elif action == "close":
                # `body` carries the optional farewell comment (empty is the
                # common case); handlers ignore it when blank.
                result = handler.close_issue(number, "", body)
            elif action == "update":
                result = handler.update_issue(number, title, body)
                for lbl in [x for x in labels.split(",") if x]:
                    add_label = getattr(handler, "add_label", None)
                    if callable(add_label):
                        add_label(number, lbl)
            elif action == "delete":
                delete_issue = getattr(handler, "delete_issue", None)
                if not callable(delete_issue):
                    result = {"status": "error",
                              "error": f"delete not supported on {platform}"}
                else:
                    result = delete_issue(number)
            else:
                result = {"status": "error", "error": f"unknown action: {action}"}
        except Exception as exc:  # platform CLIs raise on malformed output
            result = {"status": "error", "error": str(exc)[:200]}
        print(json.dumps({platform: result}, indent=2))
        raise SystemExit(0 if result.get("status") != "error" else 1)
    elif len(a) > 1 and a[1] == "pr-open-check":
        # Platform-neutral PR gate used by pr-merge-guarded. Exit 0 = an OPEN
        # PR exists for this head branch; 2 = none; 1 = platform read failed.
        result = pr_open_check(a[2] if len(a) > 2 else "")
        print(json.dumps(result, indent=2, ensure_ascii=False))
        if result["found"]:
            raise SystemExit(0)
        raise SystemExit(1 if result["error"] else 2)
    elif len(a) > 1 and a[1] == "get-issue-state":
        print(_resolve_issue_state(a[2]) if len(a) > 2 else "unknown")
    elif len(a) > 1 and a[1] == "delete-comment":
        result = delete_comment(a[2] if len(a) > 2 else "",
                                a[3] if len(a) > 3 else "",
                                a[4] if len(a) > 4 else "")
        print(json.dumps(result, indent=2, ensure_ascii=False))
        raise SystemExit(0 if isinstance(result, dict) and result.get("status") == "deleted" else 1)
    elif len(a) > 1 and a[1] == "comment":
        print(json.dumps(_comment_via_local_issue(a[2], a[3] if len(a) > 3 else ""), indent=2))
    elif len(a) > 1 and a[1] == "update-issue":
        result = update_issue(
            a[2] if len(a) > 2 else "",
            json.loads(a[3]) if len(a) > 3 else {},
            a[4] if len(a) > 4 else "",
            a[5] if len(a) > 5 else "",
        )
        print(json.dumps(result, indent=2))
        raise SystemExit(
            0 if result and all(item.get("status") == "updated" for item in result.values()) else 1
        )
    elif len(a) > 1 and a[1] == "create-discussion":
        print(json.dumps(create_discussion(a[2], a[3], a[4] if len(a) > 4 else ""), indent=2))
    elif len(a) > 1 and a[1] == "close-discussion":
        print(json.dumps(close_discussion(a[2], json.loads(a[3]) if len(a) > 3 else {}), indent=2))
    else:
        print(f"Available: {available_platforms()}")
        for h in _handlers():
            print(f"  {h.name}: repo={h.detect_repo() or '(not detected)'}")
