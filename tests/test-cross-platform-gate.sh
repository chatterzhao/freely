#!/usr/bin/env bash
# AT-001/002 — raw-20261202T095732Z. Standalone lane (not CI_CORE).
set -uo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)"
GATE="$ROOT/docs/system/workspace/scripts/quality/cross-platform-gate.py"
SB="$(mktemp -d /tmp/cpgate.XXXXXX)" || exit 1
trap 'rm -rf "$SB"' EXIT
mkdir -p "$SB/bin" "$SB/docs/system/workspace/scripts"
OK=0 BAD=0
ok() { OK=$((OK+1)); echo "  [ok] $1"; }
bad() { BAD=$((BAD+1)); echo "  [FAIL] $1"; }

# Six confirmed anti-patterns. Split literals so this test file itself is clean.
cat > "$SB/bin/bad-temp" <<'SH'
tmp="$(mktemp -t sample.XXXXXX)"
SH
cat > "$SB/docs/system/workspace/scripts/bad-path.py" <<'PY'
import os
if os.name == "nt":
    base = os.popen("cygpath -w -a /d/x").read().strip()
PYTHONPATH = base + ":" + os.environ.get("PYTHONPATH", "")
PY
cat > "$SB/docs/system/workspace/scripts/bad-lock.py" <<'PY'
import fcntl
PY
cat > "$SB/docs/system/workspace/scripts/bad-pid.py" <<'PY'
# MSYS pid namespace
os.kill(pid, 0)
PY
cat > "$SB/docs/system/workspace/scripts/bad-exec.py" <<'PY'
subprocess.run([str("sample.sh")])
PY
cat > "$SB/docs/system/workspace/scripts/bad-decode.py" <<'PY'
data.decode("gbk")
PY

python3 "$GATE" --project "$SB" --json > "$SB/report.json" 2>&1
rc=$?
[[ $rc -eq 1 ]] && ok "violations exit rc=1" || bad "violations exit rc=$rc"
for rule in CP-001 CP-002 CP-003 CP-004 CP-005 CP-006; do
  grep -q "\"$rule\"" "$SB/report.json" && ok "$rule detected" || bad "$rule missing"
done
grep -q '"line"' "$SB/report.json" && ok "report carries file:line" || bad "no line numbers"

# Compliant forms must not be reported.
cat > "$SB/bin/good-temp" <<'SH'
out="$(mktemp -d /tmp/cpgate-good.XXXXXX)"
SH
cat > "$SB/docs/system/workspace/scripts/good-all.py" <<'PY'
import os
try:
    import fcntl
except ImportError:
    fcntl = None
if fcntl is not None:
    sep = ":" if os.name != "nt" else ";"
subprocess.run(["bash", "sample.sh"])
text = data.decode("gbk", errors="replace")
process_alive(pid)  # cpgate-allow
PY
python3 "$GATE" --project "$SB" --json > "$SB/clean.json" 2>&1
rc=$?
[[ $rc -eq 1 ]] && ok "bad sample still reported after adding good files" || bad "clean rc=$rc"

rm -rf "$SB/bin" "$SB/docs"
mkdir -p "$SB/bin" "$SB/docs/system/workspace/scripts"
printf '%s\n' 'out="$(mktemp -d /tmp/only-good.XXXXXX)"' > "$SB/bin/good-temp"
python3 "$GATE" --project "$SB" --json > "$SB/onlygood.json" 2>&1
rc=$?
[[ $rc -eq 0 ]] && grep -q '"ok": true' "$SB/onlygood.json" && ok "compliant forms zero false positives" || bad "false positive on compliant forms"

echo "SUMMARY: $OK ok, $BAD failed"
[[ $BAD -eq 0 ]]
