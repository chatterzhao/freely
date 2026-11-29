#!/usr/bin/env bash
# Function-level contract: Step 0b phase gate is single-sourced and wired.
set -uo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/harness.sh"
ROOT="$UT_PROJECT_ROOT"
GATE="$ROOT/docs/system/workspace/scripts/worktree/phase_gate.py"
PRC="$ROOT/docs/system/workspace/scripts/worktree/pr-create-guarded"
MG="$ROOT/docs/system/workspace/scripts/quality/governance-merge-gate"

assert_file "$GATE" "phase_gate module exists"
python3 -c 'import ast,sys; ast.parse(open(sys.argv[1], encoding="utf-8").read())' "$GATE"
assert_rc "0" "$?" "phase_gate module parses"
assert_contains "$(cat "$PRC")" "phase_gate.py" "pr-create Step 0b uses phase_gate.py"
if [[ -e "$ROOT/bin/phase-gate" ]]; then
  assert_eq "absent" "present" "no new bin command surface"
else
  assert_eq "absent" "absent" "no new bin command surface"
fi
python3 - "$GATE" "$MG" <<'PY'
import importlib.util, re, sys
gate, mg = sys.argv[1], sys.argv[2]
spec = importlib.util.spec_from_file_location("pg", gate)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
src = open(mg, encoding="utf-8").read()
start = src.find('if phase == "dropped" and changed_paths:')
end = src.find("return errors", start)
if start < 0 or end < 0:
    sys.exit(2)
block = src[start:end]
prefixes, i = set(), 0
while True:
    j = block.find("p.startswith(", i)
    if j < 0:
        break
    k, depth = j + len("p.startswith("), 1
    while k < len(block) and depth:
        depth += (block[k] == "(") - (block[k] == ")")
        k += 1
    prefixes.update(re.findall(r'"([^"]+)"', block[j + len("p.startswith("):k - 1]))
    i = k
sys.exit(0 if prefixes == set(mod.GOVERNANCE_DOC_PREFIXES) else 1)
PY
assert_rc "0" "$?" "whitelist matches governance-merge-gate (single source)"

# ── dropped docs-only closeout lane (raw-20261129T064402Z) ──
# The verdict itself must live in lifecycle/dropped_lane.py, not be re-grown
# inside phase_gate. This keeps ONE criterion for pr-create / pr-review /
# pr-merge / wt-close and prevents the "seven special cases" drift.
LANE="$ROOT/docs/system/workspace/scripts/lifecycle/dropped_lane.py"
assert_file "$LANE" "dropped_lane module exists"
python3 - "$GATE" "$LANE" <<'PY'
import importlib.util, sys

def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

pg = load(sys.argv[1], "pg_lane")
lane = load(sys.argv[2], "dl_lane")
assert tuple(pg.GOVERNANCE_DOC_PREFIXES) == tuple(lane.GOVERNANCE_DOC_PREFIXES), \
    "phase_gate must re-export the single-source prefixes"
assert pg.classify("dropped", ["docs/B1-docs/x/issue.md"])[0] == "dropped-docs-only"
assert pg.classify("dropped", ["bin/freely"])[0] == "deny"
assert pg.classify("absorbed", ["bin/freely"])[0] == "absorbed"
assert pg.classify("proposed", ["docs/B1-docs/x/issue.md"])[0] == "deny"
PY
assert_rc "0" "$?" "phase_gate delegates the lane verdict to dropped_lane"

ut_report
