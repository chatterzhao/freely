#!/usr/bin/env bash
# lib-platform.sh — sourced by bin/issue-sync, never executed directly.
# Platform I/O: repo detection, write wrappers, platform_ids bookkeeping.
#
# raw-20261212T045433Z §C3: every platform call in this file goes through
# `platform-adapter.py`. The shell used to speak the platform CLIs directly,
# which meant a third place to teach when a platform was added and a silent
# second implementation of the write contract.

# ── adapter entry points ─────────────────────────────────

_platform_adapter_py() {
  printf '%s\n' "$ROOT_DIR/docs/system/workspace/scripts/sync/platform-adapter.py"
}

_platform_roles_json() {
  python3 "$(_platform_adapter_py)" roles 2>/dev/null | tr -d '\r' || true
}

# Print one field of the role snapshot, one list item per line.
# Returns non-zero when the snapshot cannot be read so callers keep the legacy
# (all-configured-platform) behaviour instead of guessing a role.
# CR is stripped for the same reason as repo detection: a value like "gitee\r"
# would make every role comparison fail open.
_roles_field() {
  local field="$1"
  FIELD="$field" python3 -c 'import json, os, sys
field = os.environ.get("FIELD", "")
try:
    payload = json.load(sys.stdin)
except Exception:
    raise SystemExit(1)
value = payload.get(field)
if isinstance(value, list):
    for item in value:
        sys.stdout.write(str(item) + "\n")
elif isinstance(value, bool):
    sys.stdout.write("1\n" if value else "0\n")
elif value is not None:
    sys.stdout.write(str(value) + "\n")
' | tr -d '\r'
}

_platform_configured() {
  local configured parsed=""
  configured="$(python3 "$(_platform_adapter_py)" configured-platforms 2>/dev/null || true)"
  if [[ -n "$configured" ]]; then
    parsed="$(printf '%s' "$configured" | python3 -c 'import json, sys
try:
    data = json.load(sys.stdin)
except Exception:
    raise SystemExit(1)
if not isinstance(data, list):
    raise SystemExit(1)
for item in data:
    print(item)
' 2>/dev/null)" || parsed=""
    parsed="${parsed//$'\r'/}"
    if [[ -n "$parsed" ]]; then
      printf '%s\n' "$parsed"
      return 0
    fi
  fi
  # Adapter unavailable or answering a shape we do not understand: fall back to
  # the environment, which is where the configured set comes from anyway.
  printf '%s' "${FREELY_REPO_PLATFORMS:-}" | tr ',' '\n' | sed '/^[[:space:]]*$/d' | tr -d '\r'
}

# Repo detection belongs to the handler: `detect-repo <platform>` asks the
# adapter, so a new platform does not need another URL pattern here.
_platform_detect_repo() {
  local platform="$1"
  [[ -f "$(_platform_adapter_py)" ]] || return 0
  # NB: strip CR. Native Windows Python writes "\r\n"; a value read back into a
  # shell variable would otherwise carry a trailing CR and fail every string
  # compare (`_platform_repo_for "gitee\r"` matched nothing, so every create
  # reported "repo unknown on this checkout").
  python3 "$(_platform_adapter_py)" detect-repo "$platform" 2>/dev/null | tr -d '\r' || true
}

_gh_repo() { _platform_detect_repo github; }
_gitee_repo() { _platform_detect_repo gitee; }

_platform_repo_for() {
  case "$1" in
    gitee) printf '%s' "${GITEE_REPO:-}" ;;
    github) printf '%s' "${GH_REPO:-}" ;;
    *) printf '' ;;
  esac
}

_platform_issue_url() {
  local platform="$1" number="$2"
  case "$platform" in
    gitee) printf 'https://gitee.com/%s/issues/%s' "${GITEE_REPO:-}" "$number" ;;
    github) printf 'https://github.com/%s/issues/%s' "${GH_REPO:-}" "$number" ;;
    *) printf '' ;;
  esac
}

# ── writes: one adapter call per action ──────────────────
# argv contract: issue-write-one <platform> <action> <number> <title> <body> <labels>

_platform_write() {
  local platform="$1" action="$2"; shift 2
  FREELY_PLATFORM_REPO="$(_platform_repo_for "$platform")" \
    python3 "$(_platform_adapter_py)" issue-write-one "$platform" "$action" "$@"
}

# "<status>\t<issue_id>\t<url>" for one create attempt.
_platform_create() {
  local platform="$1" title="$2" body="$3" labels="$4"
  _platform_write "$platform" create "" "$title" "$body" "$labels" 2>/dev/null \
    | PLATFORM="$platform" python3 -c 'import json, os, sys
platform = os.environ.get("PLATFORM", "")
try:
    payload = json.load(sys.stdin)
except Exception:
    print("\t".join(["error", "", ""]))
    raise SystemExit(0)
item = payload.get(platform) or {}
print("\t".join([str(item.get("status") or "error"),
                 str(item.get("issue_id") or ""),
                 str(item.get("url") or "")]))
' | tr -d '\r'
}

# 0 = the platform accepted the write, non-zero = it did not. The adapter
# reports an intake mirror miss in its JSON; a lifecycle failure is still a
# non-zero exit, so callers keep their existing accounting.
_platform_action_ok() {
  local platform="$1" action="$2"; shift 2
  _platform_write "$platform" "$action" "$@" >/dev/null 2>&1
}

_platform_fetch() {
  local platform="$1" number="$2"
  FREELY_PLATFORM_REPO="$(_platform_repo_for "$platform")" \
    python3 "$(_platform_adapter_py)" fetch "$platform" "$number" 2>/dev/null || true
}

# Identity lookup by title through the adapter (§C3). Prints the number when a
# replica is found; empty means "no replica" or "unknown" — callers must treat
# the empty string as "keep looking", never as "closed".
_platform_find_issue_number() {
  local platform="$1" needle="$2" state="${3:-open}"
  [[ -f "$(_platform_adapter_py)" ]] || return 1
  python3 "$(_platform_adapter_py)" find-issue-by-title "$platform" "$needle" "$state" 2>/dev/null \
    | python3 -c 'import json, sys
try:
    data = json.load(sys.stdin)
except Exception:
    print("")
else:
    print(data.get("number", "") if data.get("status") == "found" else "")
' 2>/dev/null || true
}

_gh_create() {
  local title="$1" body="$2" labels="$3"
  local status issue_id url
  IFS=$'\t' read -r status issue_id url <<<"$(_platform_create github "$title" "$body" "$labels")"
  printf '%s\n' "${url:-}"
}

_gh_comment() {
  local issue_number="$1" message="$2"
  if _platform_action_ok github comment "$issue_number" "" "$message" ""; then
    echo "ok"
  else
    echo "fail"
  fi
}

_gh_close() {
  local issue_number="$1" reason="${2:-completed}"
  # The adapter closes through the platform handler; `--reason` is not part of
  # the cross-platform contract, so the closed state is what callers rely on.
  if _platform_action_ok github close "$issue_number" "" "" ""; then
    echo "ok"; return 0
  fi
  echo "fail"; return 1
}

_gh_update() {
  local issue_number="$1" title="$2" body="$3" labels="$4"
  # raw-20261207T072749Z §1.3: swallowing the write error and echoing ok made
  # GitHub write failures undetectable. Mirror _gh_close and surface the real
  # exit status to the caller.
  if _platform_action_ok github update "$issue_number" "$title" "$body" "$labels"; then
    echo "ok"; return 0
  fi
  echo "fail"; return 1
}

# ── Gitee wrappers (same adapter channel) ───────────────

_gitee_create() {
  local status issue_id url
  IFS=$'\t' read -r status issue_id url <<<"$(_platform_create gitee "${1:-}" "${2:-}" "${3:-}")"
  if [[ "$status" == "created" || "$status" == "backfilled" ]]; then
    printf '%s\n' "$issue_id"
  fi
}

_gitee_update() {
  local num="${1:-}" title="${2:-}" body="${3:-}" labels="${4:-}"
  # Preserve a cross-device `doing` claim: the document-derived labels never
  # include it, and the platform replaces the whole set (raw-20261208T080623Z).
  _platform_action_ok gitee update "$num" "$title" "$body" "$labels" && printf 'ok\n'
}

_gitee_comment() {
  _platform_action_ok gitee comment "${1:-}" "" "${2:-}" "" && printf 'ok\n'
}

_gitee_close() {
  local num="${1:-}" comment="${2:-}"
  # `close` carries the optional farewell comment in the platform contract.
  local rc=0
  _platform_write gitee close "$num" "" "$comment" "" >/dev/null 2>&1 || rc=$?
  [[ "$rc" -eq 0 ]] && return 0
  return 1
}

_gitee_cli() {
  # Kept for call sites that only need a READ (cmd-comment state probe). Writes
  # must use the explicit wrappers above so their contract stays visible.
  local action="$1"; shift
  case "$action" in
    get) _platform_fetch gitee "${1:-}" ;;
    *)
      echo "[issue-sync] unsupported gitee read action: $action" >&2
      return 2 ;;
  esac
}

# Pull the platform id out of the JSON the CLI prints.
_gitee_issue_number_from_json() {
  python3 -c 'import json, sys
try:
    d = json.load(sys.stdin)
except Exception:
    print("")
else:
    print(d.get("number") or d.get("id") or "")'
}


# ── platform_ids helpers ─────────────────────────────────

_gh_issue_number() {
  local file="$1"
  python3 -c "
import yaml, json
with open('$file') as f: content = f.read()
parts = content.split('---', 2)
if len(parts) >= 3:
  fm = yaml.safe_load(parts[1]) or {}
  ids = fm.get('platform_ids', {}) or {}
  gh = ids.get('github', {}) or {}
  print(gh.get('issue_id', ''))
" 2>/dev/null || true
}

_gitee_issue_id() {
  local file="$1"
  python3 -c "
import yaml
yaml.SafeLoader.yaml_implicit_resolvers.pop('tag:yaml.org,2002:timestamp', None)
with open('$file') as f: content = f.read()
parts = content.split('---', 2)
if len(parts) >= 3:
  fm = yaml.safe_load(parts[1]) or {}
  ids = fm.get('platform_ids', {}) or {}
  gt = ids.get('gitee', {}) or {}
  print(gt.get('issue_id', ''))
" 2>/dev/null || true
}

_update_platform_ids() {
  local file="$1" platform="$2" issue_id="$3" url="$4"
  local ts; ts=$(date -u +"%Y-%m-%dT%H:%M:%SZ")
  python3 -c "
import yaml, re
# Disable timestamp auto-parsing to preserve datetime string format.
yaml.SafeLoader.yaml_implicit_resolvers.pop('tag:yaml.org,2002:timestamp', None)
with open('$file') as f: content = f.read()
parts = content.split('---', 2)
fm = yaml.safe_load(parts[1]) if len(parts) >= 3 else {}
fm.setdefault('platform_ids', {})

# Only update platform_ids if the issue_id actually changed.
existing = fm.get('platform_ids', {}).get('$platform', {}).get('issue_id', '')
platform_changed = (str(existing) != '$issue_id')

fm['platform_ids']['$platform'] = {'issue_id': '$issue_id', 'url': '$url', 'synced_at': '$ts'}

# Only set updated_at when platform data materially changed.
if platform_changed:
    fm['updated_at'] = '$ts'

if not fm.get('primary_platform'): fm['primary_platform'] = '$platform'

# Infer created_at from raw key timestamp when missing.
# raw-20260619T030248Z → 2026-06-19T03:02:48Z
if not fm.get('created_at'):
    local_id = fm.get('local_id', '')
    m = re.match(r'(?:raw-)?(\d{4})(\d{2})(\d{2})T(\d{2})(\d{2})(\d{2})Z', local_id or '')
    if m:
        fm['created_at'] = f\"{m[1]}-{m[2]}-{m[3]}T{m[4]}:{m[5]}:{m[6]}Z\"
    else:
        fm['created_at'] = '$ts'  # fallback

new_fm = yaml.dump(fm, default_flow_style=False, allow_unicode=True, sort_keys=False).strip()
body_text = parts[2] if len(parts) >= 3 else ''
with open('$file', 'w') as f: f.write('---\n' + new_fm + '\n---' + body_text)
" 2>/dev/null || true
}

# Fallback: search Gitee for issue by [RAW-{key}] or [I-{key}] title prefix
_gitee_find_by_local_id() {
  local local_id="$1"
  local search_prefix
  if [[ "$local_id" == raw-* ]]; then
    search_prefix="[RAW-${local_id#raw-}]"
  else
    search_prefix="[${local_id}]"
  fi
  # raw-20261209T083444Z: search EVERY state, not just `open` — a replica that
  # was already closed (or whose title drifted) used to be invisible here, so
  # `issue-sync update` reported `skipped` and the stale copy could never be
  # reconciled (permanent `content_diverged` deadlock).
  # raw-20261212T045433Z §C3: the paginated platform list loop moved into the
  # adapter (`find-issue-by-title`), which owns pagination, the 403 fallback
  # and the identity-prefix rule.
  local outcome num
  [[ -f "$(_platform_adapter_py)" ]] || return 1
  outcome="$(python3 "$(_platform_adapter_py)" find-issue-by-title \
    gitee "$search_prefix" all 2>/dev/null || true)"
  num="$(printf '%s' "$outcome" | python3 -c 'import json, sys
try:
    data = json.load(sys.stdin)
except Exception:
    print("")
else:
    print(data.get("number", "") if data.get("status") == "found" else "")
' 2>/dev/null || true)"
  [[ -n "$num" ]] && { printf '%s\n' "$num"; return 0; }
  return 1
}

# Get or find platform issue number, with fallback search by title (both platforms)
_gitee_resolve_issue_number() {
  local file="$1" local_id="$2"
  local num
  num=$(_gitee_issue_id "$file")
  if [[ -z "$num" || "$num" == "None" ]]; then
    num=$(_gitee_find_by_local_id "$local_id" || true)
    if [[ -n "$num" ]]; then
      echo "[issue-sync] found Gitee issue #$num by title search for $local_id" >&2
      _update_platform_ids "$file" "gitee" "$num" "https://gitee.com/${GITEE_REPO:-}/issues/$num"
    fi
  fi
  echo "$num"
}
