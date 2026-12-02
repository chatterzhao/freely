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

# Six confirmed anti-patterns. Each fixture line carries a rule-scoped
# `# cpgate-allow CP-00X` so the pre-commit gate (which scans staged blobs)
# does not flag the test's own deliberate negatives. The marker is stripped
# when the fixture is materialized into the sandbox, so the detector still
# sees the raw anti-pattern and must report it.
mkdir -p "$SB/strip"
cat > "$SB/strip/temp" <<'SH'
tmp="$(mktemp -t sample.XXXXXX)"  # cpgate-allow CP-001
SH
cat > "$SB/strip/path.py" <<'PY'
PYTHONPATH = "C:\\tools" + ":" + os.environ.get("PYTHONPATH", "")  # cpgate-allow CP-002
PY
cat > "$SB/strip/lock.py" <<'PY'
import fcntl  # cpgate-allow CP-003
PY
cat > "$SB/strip/pid.py" <<'PY'
# MSYS pid namespace
os.kill(pid, 0)  # cpgate-allow CP-004
PY
cat > "$SB/strip/exec.py" <<'PY'
subprocess.run([str("sample.sh")])  # cpgate-allow CP-005
PY
cat > "$SB/strip/decode.py" <<'PY'
data.decode("gbk")  # cpgate-allow CP-006
PY
python3 - "$SB" <<'PY'
import re, sys
from pathlib import Path
sb = Path(sys.argv[1])
strip = sb / "strip"
mapping = {
    "temp": "bin/bad-temp",
    "path.py": "docs/system/workspace/scripts/bad-path.py",
    "lock.py": "docs/system/workspace/scripts/bad-lock.py",
    "pid.py": "docs/system/workspace/scripts/bad-pid.py",
    "exec.py": "docs/system/workspace/scripts/bad-exec.py",
    "decode.py": "docs/system/workspace/scripts/bad-decode.py",
}
for src_name, dst in mapping.items():
    raw = (strip / src_name).read_text(encoding="utf-8")
    clean = re.sub(r"\s*#\s*cpgate-allow\s+CP-[0-9]+", "", raw)
    dest = sb / dst
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(clean, encoding="utf-8")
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

# F3/F4 regression: fail-closed diff + staged rename must not bypass the gate.
python3 "$GATE" --project "$ROOT" --changed-only --base no-such-ref-for-cpgate --json > "$SB/badref.json" 2>&1
rc=$?
[[ $rc -eq 2 ]] && grep -q "cannot establish changed paths" "$SB/badref.json" \
  && ok "unreadable diff fails closed (rc=2)" || bad "diff failure degraded to ok (rc=$rc)"

python3 - "$SB" "$GATE" <<'PY'
import subprocess, sys
from pathlib import Path
sb, gate = Path(sys.argv[1]), sys.argv[2]
repo = sb / "rename-repo"
repo.mkdir()
def git(*args):
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True)
git("init", "-q")
git("config", "user.email", "t@t")
git("config", "user.name", "t")
(repo / "clean.py").write_text("X = 1\n", encoding="utf-8")
git("add", ".")
git("commit", "-qm", "init")
git("mv", "clean.py", "renamed.py")
(repo / "renamed.py").write_text("X = 1\nimport fcntl\n", encoding="utf-8")
git("add", "-A")
r = subprocess.run([sys.executable, str(gate), "--project", str(repo), "--staged", "--json"],
                   capture_output=True, text=True)
out = r.stdout
assert r.returncode == 1, f"rename bypass: rc={r.returncode} out={out}"
assert "renamed.py" in out and "CP-003" in out, f"rename not scanned: {out}"
print("  [ok] staged rename+modify cannot bypass (CP-003 caught at new path)")
PY
[[ $? -eq 0 ]] && OK=$((OK+1)) || bad "staged rename bypass regression"

echo "SUMMARY: $OK ok, $BAD failed"
[[ $BAD -eq 0 ]]
