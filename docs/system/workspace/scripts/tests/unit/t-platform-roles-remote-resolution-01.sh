#!/usr/bin/env bash
# Function-level unit regression for raw-20261210T133154Z.
# Verifies that shell platform-role helpers resolve configured platform names
# to real git remote names, and that legacy (no primary) semantics are intact.
set -uo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/harness.sh"

UT_PROJECT_ROOT="${UT_PROJECT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../../../.." && pwd -P)}"
HELPER="$UT_PROJECT_ROOT/docs/system/workspace/scripts/runtime/platform-roles.sh"
assert_file "$HELPER" "platform-roles.sh exists"

TMP="$(ut_sandbox)"
git -C "$TMP" init -q
git -C "$TMP" remote add origin https://gitee.com/zhaoquan/freely.git
git -C "$TMP" remote add github https://github.com/chatterzhao/freely.git
mkdir -p "$TMP/.freely"

ORIGINAL_PWD="$PWD"
cd "$TMP" || exit 2
# shellcheck source=/dev/null
source "$HELPER"

cat > "$TMP/.freely/config.toml" <<'TOML'
FREELY_REPO_PLATFORMS = "gitee,github"
FREELY_PRIMARY_PLATFORM = "gitee"
FREELY_INTAKE_PLATFORMS = "github"
TOML
assert_eq "origin" "$(freely_platform_primary "$TMP")" \
  "primary platform resolves to the real gitee remote"
assert_eq "origin" "$(freely_platform_code_remotes "$TMP" | tr '\n' ' ' | sed 's/ $//')" \
  "role-based code remotes only contain the primary remote"
assert_not_contains "$(freely_platform_code_remotes "$TMP")" "github" \
  "intake platform is never a code remote"
assert_eq "" "$(freely_platform_ci "$TMP")" \
  "ci remote is empty when unconfigured"

# Legacy: no FREELY_PRIMARY_PLATFORM => every non-'all' remote stays authoritative.
cat > "$TMP/.freely/config.toml" <<'TOML'
FREELY_REPO_PLATFORMS = "gitee,github"
TOML
assert_eq "" "$(freely_platform_primary "$TMP")" \
  "legacy mode has no primary remote"
assert_eq "github origin" "$(freely_platform_code_remotes "$TMP" | tr '\n' ' ' | sed 's/ $//')" \
  "legacy mode keeps all remotes as code remotes"

cd "$ORIGINAL_PWD" || exit 2
ut_report
