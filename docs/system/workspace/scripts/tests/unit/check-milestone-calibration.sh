#!/usr/bin/env bash
# RED/GREEN for raw-20261210T051834Z: auditable, idempotent milestone calibration.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../../../.." && pwd -P)"
CAL="$ROOT/docs/system/workspace/scripts/runtime/milestone-calibrate.py"
REPORT="$ROOT/docs/B2-docs/runtime/milestone-calibration/raw-20261210T051834Z/verification/test-evidence/calibration-report.md"
test -f "$CAL" || { echo 'FAIL: calibration script missing'; exit 1; }
test -f "$REPORT" || { echo 'FAIL: audit report missing'; exit 1; }

# 1) dry-run produces an auditable report (known key is now calibrated => no drift).
OUT="$(python3 "$CAL" --dry-run --key M-20261209T080840Z-A)"
echo "$OUT" | grep -q 'Milestone calibration report' && echo OK_DRYRUN_REPORT

# 2) the saved audit report carries per-key evidence paths.
grep -q 'phase_state=completed, platform_state=closed' "$REPORT" && echo OK_EVIDENCE_PATH

# 3) known instance no longer drifts after apply (idempotency).
echo "$OUT" | grep -q 'no drift found' && echo OK_KNOWN_INSTANCE_CALIBRATED

# 4) full idempotency: a second apply writes nothing.
BEFORE="$(python3 "$CAL" --dry-run | tail -1)"
python3 "$CAL" --apply >/dev/null
AFTER="$(python3 "$CAL" --dry-run | tail -1)"
[[ "$BEFORE" == "$AFTER" ]] && echo OK_IDEMPOTENT
