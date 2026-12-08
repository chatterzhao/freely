#!/usr/bin/env bash
# Cached entry for the unit corpus (raw-20261202T125040Z).
#
# CI_CORE runs the SAME 43-script unit suite twice: once via
# `test-runtime-unit` and again inside `test-runtime-tdd-evidence.py` (its
# "unit runner discovers and passes every test" assertion). On Windows that
# second run costs ~6-7 minutes for zero new evidence.
#
# This entry runs the corpus ONCE per (content hash + environment fingerprint)
# and replays the verified stdout+rc to every consumer. Each consumer still
# asserts the full rc / "N file(s), N ok, N failed" contract, so no assertion
# is removed, no failure is translated into a pass, and CI_CORE keeps all 69
# members. The RED probe in tdd-evidence still executes its own runner on a
# mutated copy — it never touches this cache.
#
# Invalidate: set FREELY_UNIT_NO_CACHE=1 (bypass) or point
# FREELY_UNIT_CACHE_DIR elsewhere. The cache lives under .freely (gitignored)
# and is keyed by the hash of every corpus file, so any edit misses it.
set -uo pipefail

UNIT_DIR="$(cd "${FREELY_UNIT_DIR:-$(dirname "${BASH_SOURCE[0]}")}" && pwd -P)"
# unit/ -> tests -> scripts -> workspace -> system -> docs -> repo root (6 up)
ROOT_DIR="$(cd "${FREELY_ROOT_DIR:-$UNIT_DIR/../../../../../..}" && pwd -P)"
CACHE_ROOT="${FREELY_UNIT_CACHE_DIR:-$ROOT_DIR/.freely/run/unit-cache}"
NO_CACHE="${FREELY_UNIT_NO_CACHE:-0}"
CACHE_VERSION="v2"

_fingerprint() {
  {
    printf 'cache=%s\n' "$CACHE_VERSION"
    printf 'args=%s\n' "$*"
    printf 'os=%s uname=%s pyutf8=%s pyio=%s tmpdir=%s\n' \
      "${OS:-}" "$(uname -s 2>/dev/null || echo unknown)" \
      "${PYTHONUTF8:-}" "${PYTHONIOENCODING:-}" "${TMPDIR:-}"
    # Interpreter + PATH + env size decide subprocess behaviour (raw-20261205T103841Z).
    # Without them a failure produced under a broken python (e.g. no pyyaml) or a
    # bloated MSYS environment is replayed forever under a correct interpreter.
    local _py _pyreal _path_hash _env_bytes
    _py="$(command -v python3 2>/dev/null || true)"
    _pyreal=""
    if [[ -n "$_py" ]]; then
      _pyreal="$(python3 -c 'import sys; print(sys.executable)' 2>/dev/null || printf '%s' "$_py")"
    fi
    _path_hash="$(printf '%s' "${PATH:-}" | sha256sum | cut -d' ' -f1)"
    _env_bytes="$(env | wc -c | tr -d ' ')"
    printf 'py=%s pyreal=%s path=%s envbytes=%s\n' "$_py" "$_pyreal" "$_path_hash" "$_env_bytes"
    # Corpus files.
    for f in "$UNIT_DIR"/run.sh "$UNIT_DIR"/harness.sh "$UNIT_DIR"/t-*.sh; do
      [[ -f "$f" ]] || continue
      sha256sum "$f"
    done
    # Dependency fingerprint: every t-*.sh sources the runtime through
    # harness.sh, so a runtime change MUST miss the cache. Include the runtime
    # tree, the bin entrypoint and the projection lock. Paths are normalised to
    # be relative so the hash is stable across worktrees with identical content.
    local dep_root="$ROOT_DIR/docs/system/workspace/scripts/runtime"
    local f rel
    if [[ -d "$dep_root" ]]; then
      while IFS= read -r -d '' f; do
        rel="${f#"$ROOT_DIR"/}"
        printf '%s  %s\n' "$rel" "$(sha256sum "$f" | cut -d' ' -f1)"
      done < <(find "$dep_root" -type f -print0 2>/dev/null | sort -z)
    fi
    for f in "$ROOT_DIR/bin/freely" "$ROOT_DIR/projection.lock"; do
      [[ -f "$f" ]] || continue
      rel="${f#"$ROOT_DIR"/}"
      printf '%s  %s\n' "$rel" "$(sha256sum "$f" | cut -d' ' -f1)"
    done
  } | sha256sum | cut -d' ' -f1
}

KEY="$(_fingerprint "$@")"
CACHE_DIR="$CACHE_ROOT/$KEY"
OUT="$CACHE_DIR/out.log"
RC_FILE="$CACHE_DIR/rc"

if [[ "$NO_CACHE" != "1" && -f "$OUT" && -f "$RC_FILE" ]]; then
  cat "$OUT"
  exit "$(cat "$RC_FILE")"
fi

mkdir -p "$CACHE_DIR" || { bash "$UNIT_DIR/run.sh" "$@"; exit $?; }
tmp="$(mktemp "$CACHE_DIR/out.XXXXXX" 2>/dev/null || printf '%s' "$OUT.tmp")"
bash "$UNIT_DIR/run.sh" "$@" >"$tmp" 2>&1
rc=$?
mv "$tmp" "$OUT" 2>/dev/null || cp "$tmp" "$OUT"
printf '%s\n' "$rc" >"$RC_FILE"
cat "$OUT"
exit "$rc"
