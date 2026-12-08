#!/usr/bin/env bash
# Atomic env state writer with provenance. raw-20261104T080132Z.
#
# `atomic_write_env <path> [line...]` writes SCHEMA_VERSION/WRITER_PID/UPDATED_AT
# followed by the given lines into a temp file in the same directory, then
# renames it into place. Readers see either the old file or the complete new
# one — never a half-written file.
#
# `env_state_status <path>` prints ok | corrupt | missing without mutating.
set -uo pipefail

atomic_write_env() {
  local path="$1"; shift
  local dir tmp
  dir="$(dirname "$path")"
  mkdir -p "$dir" || return 1
  tmp="$(mktemp "${path}.tmp.XXXXXX")" || return 1
  {
    printf 'SCHEMA_VERSION="1"\n'
    printf 'WRITER_PID="%s"\n' "$$"
    printf 'UPDATED_AT="%s"\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)"
    printf '%s\n' "$@"
  } >"$tmp" || { rm -f "$tmp"; return 1; }
  mv -f "$tmp" "$path" || { rm -f "$tmp"; return 1; }
  return 0
}

env_state_status() {
  local path="$1"
  [[ -f "$path" ]] || { printf 'missing\n'; return 0; }
  local version
  version="$(grep '^SCHEMA_VERSION=' "$path" 2>/dev/null | head -1 | cut -d= -f2- | tr -d '"')"
  if [[ "$version" != "1" ]]; then
    printf 'corrupt\n'
    return 0
  fi
  printf 'ok\n'
  return 0
}
