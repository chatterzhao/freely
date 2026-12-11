#!/usr/bin/env python3
from __future__ import annotations
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request

from freely_user_env import bootstrap_path_hint as freely_bootstrap_env_path_hint
from freely_user_env import checked_paths_hint as freely_checked_paths_hint
from freely_user_env import default_path_hint as freely_default_env_path_hint
from freely_user_env import path_hint as freely_env_path_hint
from freely_user_env import value as freely_env_value
from utf8_text_io import configure_stdio, run_text


DEFAULT_API_BASE = "https://gitee.com/api/v5"
COMMAND_NAMES = {"list", "get", "search", "create", "update", "comment", "close", "reopen",
                 "delete-comment", "delete-branch", "label", "pr"}
DEFAULT_API_TIMEOUT_SECS = 15.0
DOING_LABEL = "doing"


def preserve_doing(labels: str, current_names: list[str]) -> str:
    """Merge an existing cross-device ``doing`` claim label into a label list.

    ``issue_create_contract.labels_for`` only derives kind/phase/severity, so a
    whole-sale Gitee PATCH would silently drop an active ``doing`` claim
    (raw-20261208T080623Z). This returns ``labels`` plus ``doing`` iff the
    platform already carries it; otherwise it is an exact no-op so
    ``remove_label``'s explicit list is never re-tainted.
    """
    names = [str(n).strip() for n in (labels or "").split(",") if str(n).strip()]
    lowers = {n.lower() for n in names}
    has_doing = any(str(n).strip().lower() == DOING_LABEL for n in (current_names or []))
    if has_doing and DOING_LABEL not in lowers:
        names.append(DOING_LABEL)
    return ",".join(names)


def detect_repo(explicit_repo: str | None) -> str:
    if explicit_repo:
        return explicit_repo
    try:
        output = run_text(
            ["git", "remote", "-v"],
            stderr=subprocess.DEVNULL,
        )
    except subprocess.CalledProcessError as exc:
        raise SystemExit(f"failed to read git remotes: {exc}") from exc
    for line in (output.stdout or "").splitlines():
        parts = line.split()
        if len(parts) < 2:
            continue
        match = re.search(r"gitee[^:/]*[:/]([^/\s]+/[^/\s]+?)(?:\.git)?$", parts[1])
        if match:
            return match.group(1)
    raise SystemExit("unable to detect Gitee repo; pass --repo owner/name")


def access_token(required: bool) -> str | None:
    token = freely_env_value("GITEE_ACCESS_TOKEN", "GITEE_TOKEN")
    if required and not token:
        raise SystemExit(
            "missing GITEE_ACCESS_TOKEN/GITEE_TOKEN; checked environment plus "
            f"{freely_checked_paths_hint()}. Put the token in {freely_default_env_path_hint()}, "
            f"or point FREELY_ENV_FILE at a custom credentials file via {freely_bootstrap_env_path_hint()}."
        )
    return token


def body_value(inline: str | None, file_path: str | None) -> str | None:
    if inline is not None and file_path is not None:
        raise SystemExit("pass either inline body text or --body-file, not both")
    if file_path is None:
        return inline
    return Path(file_path).read_text(encoding="utf-8")


def normalize_global_repo_arg(argv: list[str]) -> list[str]:
    if "--repo" not in argv:
        return argv
    command_index = None
    for index, token in enumerate(argv):
        if token in COMMAND_NAMES:
            command_index = index
            break
    if command_index is None:
        return argv
    repo_index = argv.index("--repo")
    if repo_index < command_index:
        return argv
    if repo_index + 1 >= len(argv):
        return argv
    repo_pair = argv[repo_index : repo_index + 2]
    remaining = argv[:repo_index] + argv[repo_index + 2 :]
    return repo_pair + remaining


def request_timeout_secs() -> float:
    raw = os.environ.get("GITEE_API_TIMEOUT_SECS")
    if not raw:
        return DEFAULT_API_TIMEOUT_SECS
    try:
        return float(raw)
    except ValueError:
        raise SystemExit(f"invalid GITEE_API_TIMEOUT_SECS: {raw}")


def encode_query(params: dict[str, object], *, include_empty: bool = False) -> str:
    cooked: list[tuple[str, str]] = []
    for key, value in params.items():
        if value is None:
            continue
        if value == "" and not include_empty:
            continue
        if isinstance(value, (list, tuple)):
            for entry in value:
                cooked.append((key, str(entry)))
        else:
            cooked.append((key, str(value)))
    return urllib.parse.urlencode(cooked, doseq=True)


def api_request(
    *,
    method: str,
    path: str,
    query: dict[str, object] | None = None,
    body: dict[str, object] | None = None,
    json_body: object | None = None,
    auth_required: bool,
) -> object:
    api_base = (os.environ.get("GITEE_API_BASE") or DEFAULT_API_BASE).rstrip("/")
    token = access_token(auth_required)
    query = dict(query or {})
    url = f"{api_base}{path}"
    encoded_query = encode_query(query)
    if encoded_query:
        url = f"{url}?{encoded_query}"
    payload = None
    headers = {"Accept": "application/json"}
    if token:
        # #4281: keep the token out of the URL (proxy logs, Referer, crash dumps).
        headers["Authorization"] = f"Bearer {token}"
    if json_body is not None:
        # Gitee v5 atomic label endpoints take a JSON array of label names.
        payload = json.dumps(json_body, ensure_ascii=False).encode("utf-8")
        headers["Content-Type"] = "application/json"
    elif body:
        payload = encode_query(body, include_empty=True).encode("utf-8")
        headers["Content-Type"] = "application/x-www-form-urlencoded"
    request = urllib.request.Request(url, data=payload, headers=headers, method=method)
    try:
        with urllib.request.urlopen(request, timeout=request_timeout_secs()) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", "replace")
        if exc.code in {401, 404} and not token and path.startswith("/repos/"):
            detail = (
                f"{detail} hint: repo may be private or restricted; set GITEE_ACCESS_TOKEN in "
                f"{freely_env_path_hint()}"
            )
        # #4737: Gitee reports closed-issue comments with a bare 401 and a
        # Chinese business message. Translate it into the actual cause instead
        # of forcing callers to guess between auth, path and repo settings.
        if exc.code == 401 and "当前issue已关闭评论功能" in detail:
            raise SystemExit(
                f"{method} {path} refused: the issue is CLOSED and this repository's "
                "`issue_comment` setting is false (Gitee default: closed issues do not "
                "accept comments). `can_comment` may still be true, so the web UI looks "
                "normal. Fix: reopen the issue before commenting, or enable "
                "`issue_comment=true` on the repository via PATCH /repos/{owner}/{repo}. "
                f"raw upstream: HTTP {exc.code}: {detail}"
            ) from exc
        raise SystemExit(f"{method} {path} failed: HTTP {exc.code}: {detail}") from exc


def repo_path(repo: str, suffix: str = "") -> str:
    """Path for GET operations (list/get) - includes repo name in URL."""
    owner, name = repo.split("/", 1)
    base = f"/repos/{owner}/{name}/issues"
    return f"{base}{suffix}"

def repo_path_post(repo: str, suffix: str = "") -> str:
    """Path for POST/PATCH operations - repo name goes in body."""
    owner, name = repo.split("/", 1)
    base = f"/repos/{owner}/issues"
    return f"{base}{suffix}"

def repo_name(repo: str) -> str:
    return repo.split("/", 1)[1]


def repo_path_branch(repo: str, branch: str) -> str:
    """Gitee API v5 branch deletion endpoint.

    The former GitHub-style ref path does not exist on Gitee v5 and returned
    HTTP 404 for every branch (#4137). Gitee's canonical endpoint is
    `DELETE /repos/{owner}/{repo}/branches/{branch}`.
    """
    owner, name = repo.split("/", 1)
    return f"/repos/{owner}/{name}/branches/{branch}"


def repo_path_labels(repo: str, number: str, label_name: str = "") -> str:
    """Atomic issue-label endpoints (raw-20261208T061941Z).

    Unlike the owner-level issue PATCH path, Gitee v5's label endpoints carry
    the repo name in the URL: `/repos/{owner}/{repo}/issues/{number}/labels`.
    """
    owner, name = repo.split("/", 1)
    base = f"/repos/{owner}/{name}/issues/{number}/labels"
    return f"{base}/{label_name}" if label_name else base


def cmd_label(args: argparse.Namespace) -> object:
    """Atomic label operations via Gitee v5 /issues/{n}/labels.

    add/replace send a JSON array of names (POST/PUT); remove uses the
    comma-batch DELETE path so no read-then-full-update race is possible.
    """
    repo = detect_repo(args.repo)
    action, number = args.action, args.number
    if action == "list":
        return api_request(
            method="GET",
            path=repo_path_labels(repo, number),
            auth_required=False,
        )
    if not args.labels:
        raise SystemExit("label add/remove/replace requires --labels <name[,name...]>")
    if action in ("add", "replace"):
        names = [part.strip() for part in str(args.labels).split(",") if part.strip()]
        if not names:
            raise SystemExit("--labels must contain at least one non-empty label name")
        return api_request(
            method="POST" if action == "add" else "PUT",
            path=repo_path_labels(repo, number),
            json_body=names,
            auth_required=True,
        )
    if action == "remove":
        # Slash-bearing names (e.g. kind/raw) must stay in one path segment;
        # commas are kept literal to preserve Gitee's batch-delete contract.
        encoded = urllib.parse.quote(args.labels, safe=",")
        return api_request(
            method="DELETE",
            path=repo_path_labels(repo, number, encoded),
            auth_required=True,
        )
    raise SystemExit(f"unknown label action: {action}")


def cmd_delete_branch(args: argparse.Namespace) -> object:
    repo = detect_repo(args.repo)
    return api_request(
        method="DELETE",
        path=repo_path_branch(repo, args.branch),
        auth_required=True,
    )


def cmd_list(args: argparse.Namespace) -> object:
    repo = detect_repo(args.repo)
    query = {
        "state": args.state,
        "page": args.page,
        "per_page": args.per_page,
        "labels": args.labels,
        "sort": args.sort,
        "direction": args.direction,
    }
    return api_request(method="GET", path=repo_path(repo), query=query, auth_required=False)


def cmd_search(args: argparse.Namespace) -> object:
    """Server-side keyword search via GET /search/issues.

    Gitee's search endpoint returns a BARE list (no GitHub-style
    ``{items, total_count}`` wrapper). `repo` and `state` are SEPARATE query
    params: putting `is:open` in `q` does not filter on Gitee, and `repo:` in
    `q` is wider than the dedicated `repo` param (raw-20261208T060346Z).
    A non-list payload is a read failure, not an empty result (fail-closed).
    """
    repo = detect_repo(args.repo)
    pieces = [args.q]
    if args.labels:
        for label in str(args.labels).split(","):
            label = label.strip()
            if label:
                pieces.append(f'label:"{label}"')
    query = {
        "q": " ".join(pieces),
        "repo": repo,
        "state": args.state,
        "page": args.page,
        "per_page": args.per_page,
    }
    payload = api_request(method="GET", path="/search/issues", query=query, auth_required=False)
    if not isinstance(payload, list):
        raise SystemExit("search/issues returned unexpected payload: expected a bare list")
    return payload


def cmd_get(args: argparse.Namespace) -> object:
    repo = detect_repo(args.repo)
    issue = api_request(
        method="GET",
        path=repo_path(repo, f"/{args.number}"),
        auth_required=False,
    )
    # Gitee reports `comments` as a COUNT on the issue resource, while callers
    # (platform-adapter.fetch_issue) expect the comment bodies. Fetch the list so
    # replica reconciliation can compare comments instead of always seeing none.
    if isinstance(issue, dict) and not isinstance(issue.get("comments"), list):
        try:
            comments = api_request(
                method="GET",
                path=repo_path(repo, f"/{args.number}/comments"),
                auth_required=False,
            )
        except Exception:
            comments = []
        issue["comments"] = comments if isinstance(comments, list) else []
    return issue


def cmd_create(args: argparse.Namespace) -> object:
    repo = detect_repo(args.repo)
    body = {
        "repo": repo_name(repo),
        "title": args.title,
        "body": body_value(args.body, args.body_file),
        "assignee": args.assignee,
        "collaborators": args.collaborators,
        "labels": args.labels,
        "milestone": args.milestone,
        "priority": args.priority,
    }
    return api_request(method="POST", path=repo_path_post(repo), body=body, auth_required=True)


def cmd_update(args: argparse.Namespace) -> object:
    repo = detect_repo(args.repo)
    labels = args.labels
    # Preserve the cross-device `doing` claim label before a whole-sale PATCH
    # replace (raw-20261208T080623Z). `remove_label` does not pass this flag,
    # so an explicit label removal still drops `doing` when intended.
    if labels and getattr(args, "preserve_doing", False):
        current = api_request(
            method="GET",
            path=repo_path(repo, f"/{args.number}"),
            auth_required=False,
        )
        current_names = [str(item.get("name", "")) for item in (current.get("labels") or [])
                         if isinstance(item, dict) and item.get("name")]
        labels = preserve_doing(labels, current_names)
    body = {
        "title": args.title,
        "body": body_value(args.body, args.body_file),
        "state": args.state,
        "assignee": args.assignee,
        "collaborators": args.collaborators,
        "labels": labels,
        "priority": args.priority,
    }
    return api_request(
        method="PATCH",
        path=repo_path_post(repo, f"/{args.number}"),
        body={**body, "repo": repo_name(repo)},
        auth_required=True,
    )


def cmd_comment(args: argparse.Namespace) -> object:
    repo = detect_repo(args.repo)
    return api_request(
        method="POST",
        path=repo_path(repo, f"/{args.number}/comments"),
        body={"body": body_value(args.body, args.body_file)},
        auth_required=True,
    )


def cmd_delete_comment(args: argparse.Namespace) -> object:
    """Delete one issue comment (#4740). Gitee v5 uses the repo-level
    /issues/comments/{id} endpoint, not the issue-level comments collection."""
    repo = detect_repo(args.repo)
    return api_request(
        method="DELETE",
        path=repo_path(repo, f"/comments/{args.comment_id}"),
        auth_required=True,
    )


def cmd_close(args: argparse.Namespace) -> object:
    repo = detect_repo(args.repo)
    if args.comment:
        api_request(
            method="POST",
            path=repo_path(repo, f"/{args.number}/comments"),
            body={"body": args.comment},
            auth_required=True,
        )
    return api_request(
        method="PATCH",
        path=repo_path_post(repo, f"/{args.number}"),
        body={"repo": repo_name(repo), "state": "closed"},
        auth_required=True,
    )


def cmd_pr(args: argparse.Namespace) -> object:
    """raw-20261211T141830Z: merge/close a Gitee pull request via v5 API.

    PR paths differ from issue legacy paths: PRs use
    /repos/{owner}/{repo}/pulls/{n} (verified read+write with repo-scoped token;
    a non-existent PR returns 404 "Pull Request not found", not 403).
    """
    repo = detect_repo(args.repo)
    number = str(args.number)
    if args.action == "merge":
        return api_request(
            method="PUT",
            path=f"/repos/{repo}/pulls/{number}/merge",
            json_body={"merge_method": args.merge_method or "squash"},
            auth_required=True,
        )
    if args.action == "close":
        return api_request(
            method="PATCH",
            path=f"/repos/{repo}/pulls/{number}",
            json_body={"state": "closed"},
            auth_required=True,
        )
    raise SystemExit(f"unknown pr action: {args.action}")


def reopen_request(repo: str, number: str) -> tuple[str, dict]:
    """Gitee reopen uses the same legacy path/body shape as close.

    PATCH /repos/{owner}/{repo}/issues/{number} with bare {"state": "open"}
    answers 404 "project or enterprise"; the working form is
    /repos/{owner}/issues/{number} with the repo name in the body.
    """
    return repo_path_post(repo, f"/{number}"), {"repo": repo_name(repo), "state": "open"}


def cmd_reopen(args: argparse.Namespace) -> object:
    repo = detect_repo(args.repo)
    if args.comment:
        api_request(
            method="POST",
            path=repo_path(repo, f"/{args.number}/comments"),
            body={"body": args.comment},
            auth_required=True,
        )
    path, body = reopen_request(repo, args.number)
    return api_request(
        method="PATCH",
        path=path,
        body=body,
        auth_required=True,
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Manage Gitee issues with the repository inferred from the current git remote or --repo."
    )
    parser.add_argument("--repo", help="owner/name; defaults to the current repo's Gitee remote")
    subparsers = parser.add_subparsers(dest="command", required=True)

    list_parser = subparsers.add_parser("list")
    list_parser.add_argument("--state", default="open")
    list_parser.add_argument("--labels")
    list_parser.add_argument("--page", type=str, default=1)
    list_parser.add_argument("--per-page", type=str, default=20)
    list_parser.add_argument("--sort")
    list_parser.add_argument("--direction")
    list_parser.set_defaults(func=cmd_list)

    search_parser = subparsers.add_parser("search")
    search_parser.add_argument("--q", required=True, help="search keyword (repo/state are separate params)")
    search_parser.add_argument("--state", default="open", help="open (default), all or closed")
    search_parser.add_argument("--per-page", type=str, default=20)
    search_parser.add_argument("--page", type=str, default=1)
    search_parser.add_argument("--labels", help="optional comma-separated label qualifiers added to q")
    search_parser.set_defaults(func=cmd_search)

    get_parser = subparsers.add_parser("get")
    get_parser.add_argument("number", type=str)
    get_parser.set_defaults(func=cmd_get)

    create_parser = subparsers.add_parser("create")
    create_parser.add_argument("--title", required=True)
    create_parser.add_argument("--body")
    create_parser.add_argument("--body-file")
    create_parser.add_argument("--assignee")
    create_parser.add_argument("--collaborators")
    create_parser.add_argument("--labels")
    create_parser.add_argument("--milestone")
    create_parser.add_argument("--priority")
    create_parser.set_defaults(func=cmd_create)

    update_parser = subparsers.add_parser("update")
    update_parser.add_argument("number", type=str)
    update_parser.add_argument("--title")
    update_parser.add_argument("--body")
    update_parser.add_argument("--body-file")
    update_parser.add_argument("--state")
    update_parser.add_argument("--assignee")
    update_parser.add_argument("--collaborators")
    update_parser.add_argument("--labels")
    update_parser.add_argument("--priority")
    update_parser.add_argument("--preserve-doing", action="store_true",
                               help="preserve an existing doing claim label before replace")
    update_parser.set_defaults(func=cmd_update)

    comment_parser = subparsers.add_parser("comment")
    comment_parser.add_argument("number", type=str)
    comment_parser.add_argument("--body")
    comment_parser.add_argument("--body-file")
    comment_parser.set_defaults(func=cmd_comment)

    delete_comment_parser = subparsers.add_parser("delete-comment")
    delete_comment_parser.add_argument("comment_id", type=str)
    delete_comment_parser.set_defaults(func=cmd_delete_comment)

    close_parser = subparsers.add_parser("close")
    close_parser.add_argument("number")
    close_parser.add_argument("--comment")
    close_parser.set_defaults(func=cmd_close)

    reopen_parser = subparsers.add_parser("reopen")
    reopen_parser.add_argument("number", type=str)
    reopen_parser.add_argument("--comment")
    reopen_parser.set_defaults(func=cmd_reopen)

    delete_branch_parser = subparsers.add_parser("delete-branch")
    delete_branch_parser.add_argument("branch", help="Branch name to delete (e.g. feature/raw-20260514T103532Z-foo)")
    delete_branch_parser.set_defaults(func=cmd_delete_branch)

    label_parser = subparsers.add_parser("label")
    label_parser.add_argument("action", choices=["add", "remove", "list", "replace"])
    label_parser.add_argument("number", type=str)
    label_parser.add_argument("--labels", help="comma-separated label names (add/remove/replace)")
    label_parser.set_defaults(func=cmd_label)

    pr_parser = subparsers.add_parser("pr")
    pr_parser.add_argument("action", choices=["merge", "close"])
    pr_parser.add_argument("number", type=str)
    pr_parser.add_argument("--merge-method", default="squash",
                           help="merge method for 'pr merge' (default: squash)")
    pr_parser.set_defaults(func=cmd_pr)
    return parser


def main() -> int:
    configure_stdio()
    parser = build_parser()
    args = parser.parse_args(normalize_global_repo_arg(sys.argv[1:]))
    payload = args.func(args)
    json.dump(payload, sys.stdout, ensure_ascii=False, indent=2, sort_keys=True)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
