#!/usr/bin/env bash
# Windows native-path contract (raw-20261201T042749Z).
#
# Git Bash hands MSYS paths (/d/..., /tmp/...) to scripts whose python3 is the
# native Windows interpreter, which cannot open them. Two functions must stay
# correct under that split:
#   - wt-close `_fm_get`: frontmatter is piped through stdin, decoded as UTF-8.
#   - freely-package `refuse_dangerous_output`: containment compares canonical
#     (native) forms, so MSYS input under HOME/versions is not "outside".
# Both are extracted from the shipped scripts and exercised directly, so a
# regression names the function instead of a whole lifecycle command.
set -uo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/harness.sh"

WT_CLOSE="$UT_PROJECT_ROOT/docs/system/workspace/scripts/worktree/wt-close"
PACKAGE="$UT_PROJECT_ROOT/bin/freely-package"
sandbox="$(ut_sandbox)"

# ── _fm_get: MSYS path + explicit UTF-8 decode ──────────────────────────
fm_src="$(sed -n '/^_fm_get() {/,/^}/p' "$WT_CLOSE")"
if [[ -z "$fm_src" ]]; then
  printf '  [FATAL] _fm_get not found in %s\n' "$WT_CLOSE" >&2
  exit 2
fi
cat >"$sandbox/issue.md" <<'MD'
---
phase_state: absorbed
severity: P1
---
body: 中文内容不得影响 frontmatter 读取
MD

got="$(bash -c 'eval "$1"; _fm_get "$2" phase_state' _ "$fm_src" "$sandbox/issue.md" 2>/dev/null)"
assert_eq "absorbed" "$got" "frontmatter read through MSYS path (native python3 cannot open it)"
got="$(bash -c 'eval "$1"; _fm_get "$2" severity' _ "$fm_src" "$sandbox/issue.md" 2>/dev/null)"
assert_eq "P1" "$got" "second key read from the same file"
empty_file="$sandbox/empty.md"
: >"$empty_file"
got="$(bash -c 'eval "$1"; _fm_get "$2" phase_state; printf "end"' _ "$fm_src" "$empty_file" 2>/dev/null)"
assert_eq "end" "$got" "empty file yields empty value without error"

# ── refuse_dangerous_output: canonical containment ──────────────────────
pkg_src="$(
  sed -n '/^_as_native_path() {/,/^}/p' "$PACKAGE"
  printf '\n'
  sed -n '/^refuse_dangerous_output() {/,/^}/p' "$PACKAGE"
)"
if [[ "$pkg_src" != *"refuse_dangerous_output() {"* ]]; then
  printf '  [FATAL] refuse_dangerous_output not found in %s\n' "$PACKAGE" >&2
  exit 2
fi

native() {
  if command -v cygpath >/dev/null 2>&1; then
    cygpath -m "$1"
  else
    printf '%s\n' "$1"
  fi
}

# /tmp maps to an 8.3 short form in cygpath but to the long form in `pwd -P`,
# so seed HOME_DIR from the physical path the function itself will resolve.
mkdir -p "$sandbox/home/.freely/versions"
home_abs="$(cd "$sandbox/home" && pwd -P)"
home_dir="$(native "$home_abs")/.freely"
inside="$home_abs/.freely/versions/probe"
contract="$UT_PROJECT_ROOT/docs/system/workspace/scripts/runtime/bootstrap_contract.py"

got="$(
  HOME_DIR="$home_dir" BOOTSTRAP_CONTRACT="$contract" FREELY_PACKAGE_ALLOW_OUTSIDE= \
    bash -c 'eval "$1"; OUTPUT=""; refuse_dangerous_output "$2" >/dev/null 2>&1; rc=$?; printf "%s|%s" "$rc" "$OUTPUT"' \
    _ "$pkg_src" "$inside"
)"
assert_eq "0|$(native "$home_abs")/.freely/versions/probe" "$got" \
  "MSYS path under HOME/versions is accepted and canonicalized to native"

got="$(
  HOME_DIR="$home_dir" BOOTSTRAP_CONTRACT="$contract" \
    bash -c 'eval "$1"; refuse_dangerous_output "$2" >/dev/null 2>&1; printf "%s" "$?"' \
    _ "$pkg_src" "$sandbox/outside/probe"
)"
assert_eq "1" "$got" "path outside HOME/versions is refused (no override)"

got="$(
  HOME_DIR="$home_dir" BOOTSTRAP_CONTRACT="$contract" \
    bash -c 'eval "$1"; FREELY_PACKAGE_ALLOW_OUTSIDE=1 refuse_dangerous_output "$2" >/dev/null 2>&1; printf "%s" "$?"' \
    _ "$pkg_src" "$sandbox/outside/probe"
)"
assert_eq "0" "$got" "explicit override still allows outside output"

got="$(
  HOME_DIR="$home_dir" BOOTSTRAP_CONTRACT="$contract" \
    bash -c 'eval "$1"; refuse_dangerous_output "/" >/dev/null 2>&1; printf "%s" "$?"' \
    _ "$pkg_src"
)"
assert_eq "1" "$got" "filesystem root stays refused"

# ── issue-sync: derived paths must be openable by the native interpreter ──
# bin/issue-sync embeds $file into `python3 -c ... open('$file')` throughout
# issue-sync.d. An MSYS-absolute path throws FileNotFoundError there, which the
# helpers swallow — so the sync silently does nothing. Sourcing must hand out a
# native path on Windows while never regressing POSIX passthrough.
got="$(
  ROOT_DIR="$UT_PROJECT_ROOT" bash -c 'source "$1/bin/issue-sync"; printf "%s" "$ISSUES_DIR"' _ "$UT_PROJECT_ROOT"
)"
if command -v cygpath >/dev/null 2>&1; then
  case "$got" in
    [A-Za-z]:/*) ut_ok "issue-sync ISSUES_DIR canonicalized to native ($got)" ;;
    *) ut_bad "issue-sync ISSUES_DIR is not native: $got" ;;
  esac
else
  assert_eq "$UT_PROJECT_ROOT/docs/B1-docs" "$got" "issue-sync ISSUES_DIR passes through on POSIX"
fi
got="$(
  ROOT_DIR="$UT_PROJECT_ROOT" bash -c 'source "$1/bin/issue-sync"; python3 -c "import os,sys; print(os.path.isdir(sys.argv[1]))" "$ISSUES_DIR"' _ "$UT_PROJECT_ROOT"
)"
assert_eq "True" "$got" "issue-sync derived ISSUES_DIR is readable by native python3"

ut_report
