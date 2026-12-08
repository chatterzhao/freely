#!/usr/bin/env bash
set -u
KEY=20261208T112238Z
export GIT_EDITOR=true
export PYTHONPATH=/c/Users/chatterzhao/AppData/Local/Programs/Python/Python313/Lib/site-packages
export PYTHONUTF8=1 PYTHONIOENCODING=utf-8 TMPDIR=/tmp
FW=/d/code/my-freely/freely-worktrees/fix-raw-${KEY}-absorbed-pending-close-deadlock
LOG=/d/code/my-freely/freely-worktrees/fix-raw-20261104T080305Z-schema-corpus-scale/.absorb112238.log
cd "$FW"
{
  python3 - <<'PY'
from pathlib import Path
p=Path("docs/B1-docs/raw-20261208T112238Z/issue.md")
s=p.read_text(encoding="utf-8")
s=s.replace("phase_state: proposed","phase_state: absorbed",1)
s=s.replace("absorbed_into: ''","absorbed_into: I-20261208T112238Z-A",1)
s=s.replace("promoted_children: []","promoted_children:\n  - I-20261208T112238Z-A",1)
s=s.replace("completed_at: ''","completed_at: '2026-12-08T14:40:00Z'",1)
p.write_text(s,encoding="utf-8")
print("absorbed set")
PY
  git add -A
  git commit -m "docs(raw): mark absorbed into I-20261208T112238Z-A" 2>&1 | tail -2
  echo "=== lane check ==="
  source docs/system/workspace/scripts/worktree/worktree-common.sh
  if freely_wt_raw_absorbed_pending_close_lane "$KEY" "$FW"; then echo "LANE MATCHES"; else echo "LANE NO MATCH"; fi
  echo "=== gate with flag ==="
  python3 docs/system/workspace/scripts/lifecycle/raw-reconciliation-gate.py --project "$FW" --raw-key "$KEY" --require-local --absorbed-pending-close 2>&1 | grep -E '"ok"|decision|lane' | head -4
  echo "=== DONE ==="
} > "$LOG" 2>&1
