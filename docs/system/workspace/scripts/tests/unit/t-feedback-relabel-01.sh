#!/usr/bin/env bash
# Function-level contract: `freely feedback relabel` (raw-20261210T102705Z).
#
# Before this, severity/kind could not be reclassified after create: `feedback
# edit` rejects --severity/--kind, and the only write path was the internal
# platform-adapter.py pull. This pins the dispatch + the module contract so a
# regression names the exact missing piece.
set -uo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/harness.sh"
ROOT="$(git rev-parse --show-toplevel)"
RUNTIME="$ROOT/docs/system/workspace/scripts/runtime/freely"
MODULE="$ROOT/docs/system/workspace/scripts/sync/relabel_raw.py"

# ── dispatch contract: cmd_feedback routes `relabel` to the out-of-tree module
body="$(awk '/^cmd_feedback\(\)/{flag=1} flag{print} flag && /^\}/{exit}' "$RUNTIME")"
[[ -n "$body" ]] && ut_ok "cmd_feedback() extracted" || ut_bad "cmd_feedback() extraction failed"

grep -qF 'relabel) shift; exec python3' <<<"$body" \
  && ut_ok "cmd_feedback dispatches relabel via thin exec" \
  || ut_bad "cmd_feedback lacks relabel dispatch"

grep -qF 'scripts/sync/relabel_raw.py' <<<"$body" \
  && ut_ok "dispatch points at scripts/sync/relabel_raw.py" \
  || ut_bad "dispatch target wrong"

# ── module contract: pure helpers + fail-closed conflict check
[[ -f "$MODULE" ]] && ut_ok "relabel_raw.py exists" || ut_bad "relabel_raw.py missing"
grep -qF 'def relabel(' "$MODULE" && ut_ok "relabel() present" || ut_bad "relabel() missing"
grep -qF 'severity_from_replicas' "$MODULE" \
  && ut_ok "reuses adapter severity_from_replicas (fail-closed)" \
  || ut_bad "relabel_raw.py does not reuse severity_from_replicas"
grep -qF 'severity label conflict across platforms' "$MODULE" \
  && ut_ok "conflict path raises (never guesses)" \
  || ut_bad "no explicit conflict raise"

# ── function-level behaviour: normalize helpers accept only legal values
python3 - "$MODULE" <<'PY'
import importlib.util, sys
spec = importlib.util.spec_from_file_location("relabel_under_test", sys.argv[1])
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

ok = True
def check(cond, msg):
    global ok
    print(("  [ok] " if cond else "  [FAIL] ") + msg)
    ok = ok and cond

check(mod.normalize_severity("p1") == "P1", "normalize_severity lower->upper")
check(mod.normalize_kind("FEATURE") == "feature", "normalize_kind upper->lower")
for bad, fn in [("P9", mod.normalize_severity), ("hotfix", mod.normalize_kind), ("", mod.normalize_severity)]:
    try:
        fn(bad)
        check(False, f"rejects illegal {bad!r}")
    except mod.RelabelError:
        check(True, f"rejects illegal {bad!r}")
try:
    mod.relabel("20260101T000000Z")
    check(False, "relabel() refuses with no fields")
except mod.RelabelError:
    check(True, "relabel() refuses with no --severity/--kind")
raise SystemExit(0 if ok else 1)
PY
pyrc=$?
[[ "$pyrc" -eq 0 ]] && ut_ok "behaviour: normalize + arg guards" || ut_bad "behaviour checks failed"

ut_report
