#!/usr/bin/env bash
# Function-level contract: issue-sync id resolution accepts bare raw key and raw-<key>
# (raw-20261208T045902Z / I-20261208T045902Z-A).
#
# B1 issue dirs are `docs/B1-docs/raw-<key>/`. The raw-reconciliation hint and
# several docs hand a BARE key to `freely issue-sync promote-finalize <key>`,
# while cmd-promote-finalize inlined `$ISSUES_DIR/$raw_id/issue.md` and failed.
# `_issue_file_for` is the single resolver and must fall back to `raw-<id>`.
set -uo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/harness.sh"

ROOT="$(git rev-parse --show-toplevel)"
LIB="$ROOT/bin/issue-sync.d/lib-frontmatter.sh"
PROMOTE="$ROOT/bin/issue-sync.d/cmd-promote.sh"
PROMOTE_FINALIZE="$ROOT/bin/issue-sync.d/cmd-promote-finalize.sh"

[[ -f "$LIB" ]] && ut_ok "lib-frontmatter exists" || ut_bad "lib-frontmatter missing"

# ── sandbox with a B1 raw-<key> tree and a B2 I-* tree ──
ROOT_DIR="$(ut_sandbox)"
ISSUES_DIR="$ROOT_DIR/docs/B1-docs"
mkdir -p "$ISSUES_DIR/raw-KEYX" "$ROOT_DIR/docs/B2-docs/epic/story/raw-KEYX/issues"
printf 'raw body\n' > "$ISSUES_DIR/raw-KEYX/issue.md"
printf 'i body\n'   > "$ROOT_DIR/docs/B2-docs/epic/story/raw-KEYX/issues/I-KEYX-A.md"

# shellcheck source=/dev/null
source "$LIB"

r_bare="$(_issue_file_for KEYX 2>/dev/null || true)"
assert_eq "$ISSUES_DIR/raw-KEYX/issue.md" "$r_bare" "bare key resolves raw-<key>/issue.md"

r_prefixed="$(_issue_file_for raw-KEYX 2>/dev/null || true)"
assert_eq "$ISSUES_DIR/raw-KEYX/issue.md" "$r_prefixed" "raw-<key> resolves"

r_b2="$(_issue_file_for I-KEYX-A 2>/dev/null || true)"
assert_eq "$ROOT_DIR/docs/B2-docs/epic/story/raw-KEYX/issues/I-KEYX-A.md" "$r_b2" "B2 I-* resolves (no regression)"

if _issue_file_for NOPE >/dev/null 2>&1; then
  ut_bad "unknown id must fail to resolve"
else
  ut_ok "unknown id fails to resolve"
fi

# ── promote family must reuse the single resolver (no inline path concat) ──
for cmd in "$PROMOTE" "$PROMOTE_FINALIZE"; do
  name="$(basename "$cmd")"
  if grep -q '_issue_file_for' "$cmd"; then
    ut_ok "$name uses _issue_file_for"
  else
    ut_bad "$name must use _issue_file_for (not inline \$ISSUES_DIR/\$id)"
  fi
  if grep -qE 'ISSUES_DIR/\$(raw_id|local_id)/issue\.md' "$cmd"; then
    ut_bad "$name still inlines \$ISSUES_DIR/\$raw_id/issue.md"
  else
    ut_ok "$name has no inline \$ISSUES_DIR/\$raw_id path concat"
  fi
done

if [[ ${UT_FAIL} -eq 0 ]]; then
  echo "SUMMARY: all checks passed"
fi
ut_report
