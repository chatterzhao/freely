#!/usr/bin/env bash
set -euo pipefail

freely_wt_current_branch() {
  git symbolic-ref --quiet --short HEAD || true
}

freely_wt_is_test_pre_merge_branch() {
  local branch="${1:-}"
  [[ "$branch" == test-pre-merge-* ]]
}

freely_wt_first_test_pre_merge_branch() {
  git for-each-ref --format='%(refname:short)' 'refs/heads/test-pre-merge-*' 2>/dev/null | head -n 1
}

freely_wt_primary_worktree() {
  local _wt_raw
  _wt_raw="$(git worktree list --porcelain 2>/dev/null || true)"
  printf '%s\n' "$_wt_raw" | awk '/^worktree / {print $2; exit}'
}

freely_wt_current_path() {
  pwd -P
}

freely_wt_is_primary_worktree() {
  local primary current
  primary="$(freely_wt_primary_worktree)"
  current="$(freely_wt_current_path)"
  [[ "$current" == "$primary" ]]
}

freely_wt_pick_parking_branch() {
  local test_pre_merge_branch=""
  if git show-ref --verify --quiet refs/heads/develop; then
    echo "develop"
  elif test_pre_merge_branch="$(freely_wt_first_test_pre_merge_branch)" && [[ -n "$test_pre_merge_branch" ]]; then
    echo "$test_pre_merge_branch"
  else
    echo "main"
  fi
}

freely_wt_sanitize_name() {
  local s="$1"
  s="$(printf '%s' "$s" | sed -E 's/[^A-Za-z0-9._-]+/-/g; s/-+/-/g; s/^-+//; s/-+$//')"
  printf '%s' "$s"
}

freely_wt_dir_name_for_branch() {
  local branch="$1"
  local safe prefix stamp suffix dir_name
  safe="$(freely_wt_sanitize_name "$branch")"

  prefix="$(printf '%s\n' "$safe" | sed -nE 's/^(.*[^0-9-])-?([0-9]{8}-[0-9]{4,6})(-.*)?$/\1/p')"
  stamp="$(printf '%s\n' "$safe" | sed -nE 's/^(.*[^0-9-])-?([0-9]{8}-[0-9]{4,6})(-.*)?$/\2/p')"
  suffix="$(printf '%s\n' "$safe" | sed -nE 's/^(.*[^0-9-])-?([0-9]{8}-[0-9]{4,6})(-(.*))?$/\4/p')"

  if [[ -z "$stamp" ]]; then
    prefix="$(printf '%s\n' "$safe" | sed -nE 's/^(.*[^0-9-])-?([0-9]{8})(-.*)?$/\1/p')"
    stamp="$(printf '%s\n' "$safe" | sed -nE 's/^(.*[^0-9-])-?([0-9]{8})(-.*)?$/\2/p')"
    suffix="$(printf '%s\n' "$safe" | sed -nE 's/^(.*[^0-9-])-?([0-9]{8})(-(.*))?$/\4/p')"
  fi

  if [[ -z "$stamp" || -z "$prefix" ]]; then
    printf '%s' "$safe"
    return 0
  fi

  dir_name="$stamp"
  [[ -n "$prefix" ]] && dir_name="${dir_name}-${prefix}"
  [[ -n "$suffix" ]] && dir_name="${dir_name}-${suffix}"
  freely_wt_sanitize_name "$dir_name"
}

freely_wt_root_dir() {
  local primary repo_name parent_dir
  primary="$(freely_wt_primary_worktree)"
  repo_name="$(basename "$primary")"
  parent_dir="$(dirname "$primary")"
  echo "${parent_dir}/${repo_name}-worktrees"
}

freely_wt_repo_name() {
  basename "$(freely_wt_primary_worktree)"
}

freely_wt_relative_root_dir() {
  echo "../$(freely_wt_repo_name)-worktrees"
}

freely_wt_assert_strict_root() {
  local root primary
  root="$(freely_wt_root_dir)"
  primary="$(freely_wt_primary_worktree)"
  case "$root" in
    "$primary"|"$primary"/*)
      cat <<MSG >&2
[HOOK] Worktree root invalid: '$root'
Rules:
- worktree root must be sibling to project: <project_parent>/<project_name>-worktrees
- creating worktrees inside project directory is forbidden
MSG
      return 1
      ;;
  esac
}

freely_wt_target_path_for_branch() {
  local branch="$1"
  local safe root
  safe="$(freely_wt_dir_name_for_branch "$branch")"
  root="$(freely_wt_root_dir)"
  echo "${root}/${safe}"
}

freely_wt_relative_target_for_branch() {
  local branch="$1"
  local safe root
  safe="$(freely_wt_dir_name_for_branch "$branch")"
  root="$(freely_wt_relative_root_dir)"
  echo "${root}/${safe}"
}

freely_wt_existing_for_branch() {
  local branch="$1" _wt_raw
  _wt_raw="$(git worktree list --porcelain 2>/dev/null || true)"
  printf '%s\n' "$_wt_raw" | awk -v b="refs/heads/$branch" '
    { sub(/\r$/, "") }  # Windows git writes CRLF; an exact match would fail
    $1=="worktree" {wt=$2}
    $1=="branch" && $2==b {print wt; exit}
  '
}

# Dedicated sibling worktree for a branch, excluding the primary worktree.
# pre-commit.sh uses this to reject commits in the primary worktree when a
# dedicated worktree exists; post-checkout.sh uses the same semantics inline.
freely_wt_existing_dedicated_for_branch() {
  local branch="$1" existing
  existing="$(freely_wt_existing_for_branch "$branch")"
  if [[ -n "$existing" && "$existing" == "$(freely_wt_primary_worktree)" ]]; then
    return 0
  fi
  printf '%s
' "$existing"
}

freely_wt_path_in_root() {
  local candidate_path="$1"
  local root
  root="$(freely_wt_root_dir)"
  [[ "$candidate_path" == "$root" || "$candidate_path" == "$root"/* ]]
}

freely_wt_assert_existing_in_strict_root() {
  local branch="$1"
  local existing
  existing="$(freely_wt_existing_for_branch "$branch")"
  if [[ -n "$existing" && "$existing" == "$(freely_wt_primary_worktree)" ]]; then
    return 0
  fi
  [[ -z "$existing" ]] && return 0
  freely_wt_path_in_root "$existing" && return 0
  cat <<MSG >&2
[HOOK] Existing worktree path invalid for branch '$branch':
  $existing
Rules:
- use sibling root only: <project_parent>/<project_name>-worktrees
MSG
  return 1
}

freely_wt_validate_branch_base() {
  local b="$1"
  case "$b" in
    feature/premerge-*)
      local test_pre_merge_branch=""
      test_pre_merge_branch="$(freely_wt_first_test_pre_merge_branch)"
      if [[ -n "$test_pre_merge_branch" ]]; then
        git merge-base --is-ancestor "$test_pre_merge_branch" "$b"
      else
        git merge-base --is-ancestor develop "$b"
      fi
      ;;
    feature/*)
      git show-ref --verify --quiet refs/heads/develop || return 0
      git merge-base --is-ancestor develop "$b"
      ;;
    release/*)
      git show-ref --verify --quiet refs/heads/develop || return 0
      git merge-base --is-ancestor develop "$b"
      ;;
    hotfix/*)
      git show-ref --verify --quiet refs/heads/main || return 0
      git merge-base --is-ancestor main "$b"
      ;;
    *)
      return 0
      ;;
  esac
}

freely_wt_resolve_target_path() {
  local branch="$1"
  local target hash_suffix
  target="$(freely_wt_target_path_for_branch "$branch")"
  if [[ -e "$target" ]]; then
    hash_suffix="$(printf '%s' "$branch" | sha1sum | awk '{print substr($1,1,8)}')"
    echo "${target}-${hash_suffix}"
    return 0
  fi
  echo "$target"
}

# ── Dev↔Test consistency gate ─────────────────────────────
# Called by pr-create-guarded, pr-review-guarded, pr-merge-guarded, wt-close.
# Checks that the dev worktree and its paired test worktree have identical commits.
# If not → blocks with merge/cherry-pick + re-run test-GREEN guidance.
#
# Usage: freely_wt_assert_dev_test_consistent <raw_key>
#   raw_key: timestamp portion of the raw key (e.g. 20260629T025659Z)
#
# Exit 0 if consistent (or no test worktree exists).
# Exit 1 with a detailed error message if inconsistent.
freely_wt_assert_dev_test_consistent() {
  local _raw_key="$1"
  [[ -n "$_raw_key" ]] || return 0

  # Find the test worktree for this raw key
  local _test_wt
  _test_wt=$(git worktree list --porcelain 2>/dev/null | awk -v k="test-pre-merge-$_raw_key" '
    $1=="worktree" { wt=$2 }
    $1=="branch" && $2 ~ k { print wt; exit }
  ')
  [[ -z "$_test_wt" || ! -d "$_test_wt" ]] && return 0  # no test worktree, skip

  # Find the dev worktree (fix/* or feature/* with same raw key)
  local _dev_wt _dev_branch
  while IFS= read -r line; do
    case "$line" in
      worktree*) _dev_wt="${line#worktree }" ;;
      branch*)
        local _br="${line#branch }"
        case "$_br" in
          *fix/raw-*$_raw_key*|*feature/raw-*$_raw_key*)
            _dev_branch="${_br#refs/heads/}"
            break
            ;;
        esac
        _dev_wt=""
        ;;
    esac
  done < <(git worktree list --porcelain 2>/dev/null)

  [[ -z "$_dev_wt" || -z "$_dev_branch" ]] && return 0  # no dev worktree, skip

  # Check 1: test has commits not in dev
  local _missing
  _missing=$(git -C "$_test_wt" log --oneline --no-merges "$_dev_branch..HEAD" 2>/dev/null || true)
  if [[ -n "$_missing" ]]; then
    cat >&2 <<FREELY_CONSISTENCY_ERR
╔══════════════════════════════════════════════════════════════╗
║  ⚠️  开发与测试工位不一致 — 测试工位有提交未同步到开发工位    ║
╠══════════════════════════════════════════════════════════════╣
║  开发工位: $_dev_wt ($_dev_branch)
║  测试工位: $_test_wt
║                                                              ║
║  以下提交在测试工位但不在开发工位:                              ║
║  $_missing
║                                                              ║
║  请用 merge（首选）或 cherry-pick 同步:                        ║
║    cd $_dev_wt
║    git merge $_dev_branch                                     ║
║    # 或 cherry-pick 特定 commit:                               ║
║    git cherry-pick \$(git -C $_test_wt log --format=%H --no-merges $_dev_branch..HEAD)
║                                                              ║
║  同步后必须重跑 test-GREEN（skill:freely-test-GREEN-execution）。     ║
║  开发与测试一致 + 全部 green 后才能继续。                       ║
╚══════════════════════════════════════════════════════════════╝
FREELY_CONSISTENCY_ERR
    return 1
  fi

  # Check 2: dev has commits not in test — auto-merge to keep in sync
  _missing=$(git -C "$_test_wt" log --oneline --no-merges "HEAD..$_dev_branch" 2>/dev/null || true)
  if [[ -n "$_missing" ]]; then
    git -C "$_test_wt" merge "$_dev_branch" --no-edit 2>/dev/null || true
    echo "[auto-merge] $_dev_branch → $_test_wt: 有新内容 merge 到测试工位，请根据情况在测试工位跑测试" >&2
  fi

  return 0
}

# ── Configured-platform raw reconciliation gate ───────────
# Read-only: no local metadata or remote platform mutation is permitted here.
# Print an actionable summary instead of dumping a multi-KB JSON receipt
# (including full issue bodies) into the operator's terminal.
_freely_print_replica_receipt_summary() {
  python3 - "$1" <<'PY'
import json, sys
path = sys.argv[1]
try:
    with open(path, encoding="utf-8") as stream:
        receipt = json.load(stream)
except Exception:
    print(open(path, encoding="utf-8", errors="replace").read()[:2000], file=sys.stderr)
    raise SystemExit(0)
print(f"[raw-reconciliation] decision={receipt.get('decision')} ok={receipt.get('ok')}", file=sys.stderr)
for item in receipt.get("diagnostics") or []:
    scope, code = item.get("scope", "?"), item.get("code", "?")
    print(f"[raw-reconciliation] {scope}: {code} — {str(item.get('detail') or '')[:240]}", file=sys.stderr)
    command = item.get("suggested_command")
    if command:
        print(f"[raw-reconciliation] 修复命令: {command}", file=sys.stderr)
print(f"[raw-reconciliation] full receipt: {path}", file=sys.stderr)
PY
}

# ── dropped docs-only closeout lane (raw-20261129T064402Z) ──
# A dropped raw's issue.md is judgment evidence, not a platform mirror: it has
# no H1 and its body intentionally differs from the original issue.  The lane
# check reads the phase ALONE — never `git diff` — because reconciliation also
# runs after the merge, when `develop...HEAD` is empty and a diff-based test
# would silently stop firing exactly when wt-close needs it.
# Returns 0 when this raw is a dropped closeout.
freely_wt_raw_closeout_lane() {
  local _raw_key="$1" _project="${2:-$(git rev-parse --show-toplevel)}"
  [[ -n "$_raw_key" ]] || return 1
  _raw_key="${_raw_key#raw-}"
  local _doc="$_project/docs/B1-docs/raw-$_raw_key/issue.md"
  [[ -f "$_doc" ]] || return 1
  local _phase
  _phase="$(sed -n '/^---$/,/^---$/p' "$_doc" 2>/dev/null \
    | sed -n 's/^phase_state:[[:space:]]*//p' \
    | tr -d "'\"" \
    | tr -d '[:space:]' \
    | head -1)"
  [[ "$_phase" == "dropped" ]]
}

# ── absorbed pending platform close lane (raw-20261208T112238Z) ──
# pr-create Step 0b requires replicas consistent, but issue-sync close requires
# a PR to develop (or code in develop) first — mutual precondition deadlock.
# Narrow escape: local absorbed + promoted_children + platform replicas exist
# and are OPEN. Skip ONLY the local dimension; platform close still happens at
# pr-merge, recorded as sync-debt. Never applies to dropped/proposed or when
# platform replicas are absent/diverged.
freely_wt_raw_absorbed_pending_close_lane() {
  local _raw_key="$1" _project="${2:-$(git rev-parse --show-toplevel)}"
  [[ -n "$_raw_key" ]] || return 1
  _raw_key="${_raw_key#raw-}"
  local _doc="$_project/docs/B1-docs/raw-$_raw_key/issue.md"
  [[ -f "$_doc" ]] || return 1
  python3 - "$_doc" <<'PY'
import re, sys
from pathlib import Path
s = Path(sys.argv[1]).read_text(encoding="utf-8", errors="replace")
m = re.search(r"^---\s*\n(.*?)\n---", s, re.S)
if not m:
    sys.exit(1)
fm = m.group(1)
phase = re.search(r"^phase_state:\s*['\"]?([a-z_]+)", fm, re.M)
children = re.search(r"^promoted_children:\s*\n\s*-\s+\S", fm, re.M)
sys.exit(0 if (phase and phase.group(1) == "absorbed" and children) else 1)
PY
}

freely_wt_assert_raw_reconciled_readonly() {
  local _raw_key="$1" _project="${2:-$(git rev-parse --show-toplevel)}"
  [[ -n "$_raw_key" ]] || return 0
  _raw_key="${_raw_key#raw-}"
  local _script_root
  _script_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)"
  local _gate="$_script_root/lifecycle/raw-reconciliation-gate.py"
  [[ -f "$_gate" ]] || { echo "[raw-reconciliation] gate script missing: $_gate" >&2; return 1; }
  # One place decides the lane; every caller (pr-create / pr-review / pr-merge /
  # wt-close) inherits it.  Build the argv explicitly: macOS bash 3.2 expands an
  # empty array under `set -u` into a stray empty argument.
  local _gate_args=(--project "$_project" --raw-key "$_raw_key" --require-local)
  if freely_wt_raw_closeout_lane "$_raw_key" "$_project"; then
    _gate_args+=(--dropped-docs-only)
  elif freely_wt_raw_absorbed_pending_close_lane "$_raw_key" "$_project"; then
    _gate_args+=(--absorbed-pending-close)
    # Platform reads during a transport blip are unknown (debt), not a verdict.
    # raw-20261208T112238Z: absorbed+pending-close already skips LOCAL; allowing
    # degraded keeps unreadable platforms as debt instead of a false block.
    _gate_args+=(--allow-degraded)
  fi
  # A transport blip is not a verdict.  Retry only while the receipt carries no
  # fact-level diagnostic: `missing`/`diverged`/`ambiguous` never improve with
  # another attempt, so we fail fast on those and retry on `unknown` alone.
  # Classification reads the diagnostics array, never the raw body text: the
  # body itself may legitimately contain the words "missing" or "diverged".
  local _attempt _receipt _verdict
  for _attempt in 1 2 3; do
    _receipt="$(mktemp /tmp/freely-replica-assert.XXXXXX)"
    if FREELY_PROJECT_ROOT="$_project" python3 "$_gate" "${_gate_args[@]}" > "$_receipt" 2>&1; then
      rm -f "$_receipt"
      return 0
    fi
    _verdict=$(python3 - "$_receipt" <<'PY'
import json, sys
facts = {"missing", "missing_replica", "content_diverged", "ambiguous",
         "non_canonical_title", "raw_key_mismatch", "no_configured_platforms"}
try:
    with open(sys.argv[1]) as stream:
        receipt = json.load(stream)
except Exception:
    print("facts")
else:
    codes = {item.get("code") for item in (receipt.get("diagnostics") or []) if isinstance(item, dict)}
    print("facts" if codes & facts else "retry")
PY
)
    if [[ "$_verdict" == "facts" ]]; then
      _freely_print_replica_receipt_summary "$_receipt"
      return 1
    fi
    [[ "$_attempt" -lt 3 ]] && sleep 1
  done
  _freely_print_replica_receipt_summary "$_receipt"
  return 1
}
