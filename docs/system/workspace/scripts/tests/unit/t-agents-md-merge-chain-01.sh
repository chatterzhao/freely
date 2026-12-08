#!/usr/bin/env bash
# Function-level contract for the AGENTS.md generator merge chain (raw-20261104T080152Z).
#
# LAWS.md:53 says test-pre-merge-* must NEVER be a develop merge source. The
# inline heredoc inside ensure_project_agents_md used to write the wrong chain.
# This exercises the real function against a throwaway project and asserts the
# GENERATED text, not the source.
set -uo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/harness.sh"

ROOT="$(git rev-parse --show-toplevel)"
ut_load_runtime
ut_require_function ensure_project_agents_md

proj="$(ut_sandbox)"
printf '# Existing project agent entry\n' > "$proj/AGENTS.md"

# Generate: AGENTS.md exists but lacks the Freely section, so the inline template is appended.
if ensure_project_agents_md "$proj" >/dev/null 2>&1; then
  ut_ok "ensure_project_agents_md ran"
else
  ut_bad "ensure_project_agents_md failed"
fi

out="$(cat "$proj/AGENTS.md" 2>/dev/null || true)"

# 1) No wrong merge-source claim (test-pre-merge* immediately dotted to develop).
if printf '%s\n' "$out" | grep -qE 'test-pre-merge[^ ]*[[:space:]]*(→|->)[[:space:]]*develop'; then
  ut_bad "generated AGENTS must not present test-pre-merge as a develop merge source"
else
  ut_ok "generated AGENTS has no test-pre-merge→develop claim"
fi

# 2) Guarded merge chain present.
for token in pr-create-guarded pr-review-guarded pr-merge-guarded; do
  if printf '%s\n' "$out" | grep -q "$token"; then
    ut_ok "generated AGENTS references $token"
  else
    ut_bad "generated AGENTS missing guarded merge token: $token"
  fi
done

# 3) No retired skill names / legacy --skill flag.
if printf '%s\n' "$out" | grep -qE 'freely-(fix|feature|feat)-execution'; then
  ut_bad "generated AGENTS contains retired skill name"
else
  ut_ok "generated AGENTS has no retired skill name"
fi
if printf '%s\n' "$out" | grep -q -- '--skill'; then
  ut_bad "generated AGENTS contains legacy --skill flag"
else
  ut_ok "generated AGENTS has no legacy --skill flag"
fi

# 4) Guard test is wired into bin/test-all CORE + CI_CORE.
n=$(grep -c 'test-agents-md-merge-chain.py' "$ROOT/bin/test-all" || true)
assert_eq "2" "$n" "test-agents-md-merge-chain.py registered in CORE and CI_CORE"

ut_report
