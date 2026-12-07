#!/usr/bin/env bash
# Function-level contract: platform id discovery for `feedback edit` is an
# independent, testable module and the runtime wires to it without inline
# `python3 -c` (raw-20261206T081327Z).
set -uo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/harness.sh"
ROOT="$(git rev-parse --show-toplevel)"
MODULE="$ROOT/docs/system/workspace/scripts/sync/feedback_edit_discovery.py"
RUNTIME="$ROOT/docs/system/workspace/scripts/runtime/freely"

[[ -f "$MODULE" ]] && ut_ok "discovery module exists" || ut_bad "discovery module missing"

python3 - "$MODULE" <<'PY' && ut_ok "module parses ids and rejects partial discovery" || ut_bad "module contract failed"
import importlib.util
import sys
spec = importlib.util.spec_from_file_location("feedback_edit_discovery", sys.argv[1])
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
ids = m.build_platform_ids({"github": {"issue_number": "4864"}, "gitee": {"issue_number": "IL0S92"}})
assert ids == {"github": {"issue_id": "4864"}, "gitee": {"issue_id": "IL0S92"}}, ids
assert "platform_ids:" in m.render_feedback_edit_issue("raw-x", ids)
errors = m.platform_discovery_errors({"github": {"issue_number": "4864"}, "gitee": {}})
assert errors and "gitee" in errors[0], errors
PY

edit="$(awk '/^cmd_feedback\(\)/{flag=1} flag{print} flag && /^\}/{exit}' "$RUNTIME" | awk '/if \[\[ ! -f "\$_issue_file" \]\]/{flag=1} flag{print} flag && /^    fi$/{exit}')"
grep -qF 'feedback_edit_discovery.py' <<<"$edit" \
  && ut_ok "edit discovery calls the shared module" \
  || ut_bad "edit discovery does not call the module"
if grep -qF 'python3 -c' <<<"$edit"; then
  ut_bad "edit discovery still inlines python -c"
else
  ut_ok "edit discovery has no inline python -c"
fi

DOGFOOD="$ROOT/docs/system/workspace/scripts/tests/test-feedback-edit-dogfood"
grep -qF 'DEV_DIR="${ROOT_DIR/test-pre-merge-/fix-raw-}"' "$DOGFOOD" \
  && ut_ok "dogfood maps test worktree to raw dev worktree" \
  || ut_bad "dogfood dev path mapping is wrong"
grep -qF 'get-issue-state' "$DOGFOOD" \
  && ut_ok "dogfood verifies real platform closure" \
  || ut_bad "dogfood trusts local close result without platform check"

lines=$(wc -l < "$RUNTIME"); budget=$(cat "$ROOT/docs/system/workspace/scripts/runtime/.size-budget")
[[ "$lines" -le "$budget" ]] && ut_ok "runtime size within budget ($lines/$budget)" || ut_bad "runtime over budget ($lines/$budget)"
