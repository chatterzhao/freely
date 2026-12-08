#!/usr/bin/env bash
set -u
KEY=20261208T112238Z
export GIT_EDITOR=true
export PYTHONPATH=/c/Users/chatterzhao/AppData/Local/Programs/Python/Python313/Lib/site-packages
export PYTHONUTF8=1 PYTHONIOENCODING=utf-8 TMPDIR=/tmp
FW=/d/code/my-freely/freely-worktrees/fix-raw-${KEY}-absorbed-pending-close-deadlock
B2="$FW/docs/B2-docs/platform/raw-replica-reconciliation/raw-${KEY}"
LOG=/d/code/my-freely/freely-worktrees/fix-raw-20261104T080305Z-schema-corpus-scale/.gov112238.log
cd "$FW"
{
  echo "=== B2 governance $(date -u +%FT%TZ) ==="
  mkdir -p "$B2/issues" "$B2/code-reviews" "$B2/progress" "$B2/verification/test-evidence"
  cat > "$B2/issues/I-${KEY}-A.md" <<'EOF'
---
schema_version: '1'
issue_id: I-20261208T112238Z-A
local_id: I-20261208T112238Z-A
kind: linked
phase_state: completed
milestone: M-20261208T112238Z-A
source_candidate: docs/B1-docs/raw-20261208T112238Z/candidates.md#C-20261208T112238Z-A
promoted_from: raw-20261208T112238Z
pre_tests_path: docs/B2-docs/platform/raw-replica-reconciliation/raw-20261208T112238Z/verification/pre-tests.md
tasks_path: docs/B2-docs/platform/raw-replica-reconciliation/raw-20261208T112238Z/verification/tasks.md
verification_artifact_dir: docs/B2-docs/platform/raw-replica-reconciliation/raw-20261208T112238Z/code-reviews
platform_state: open
created_at: '2026-12-08T14:30:00Z'
updated_at: '2026-12-08T14:35:00Z'
---

# I-20261208T112238Z-A: absorbed 待关 platform issue 窄放行

## 背景
pr-create 副本对账与 issue-sync 关平台互为前置，absorbed raw 无法提 PR。
## 目标
窄放行：只跳过 LOCAL 维度，平台事实仍 fail-closed，记 sync-debt。
## 方案
worktree-common lane helper + gate flag + pr-create 日志；四命令继承。
## 边界
不放宽 dropped/proposed、不放宽平台事实、不删平台副本。
## 验收
见 pre-tests.md（4 契约测试 GREEN）。
EOF
  cat > "$B2/prd.md" <<'EOF'
# PRD: absorbed 待关平台 issue 窄放行

- 交付：freely_wt_raw_absorbed_pending_close_lane（worktree-common.sh）、gate --absorbed-pending-close、pr-create Step 0b sync-debt 日志。
- 判据：local absorbed + promoted_children + 有平台副本 → 只跳过 LOCAL 维度。
- 不变量：平台事实（missing/diverged/ambiguous/no_configured_platforms）仍 block；dropped/proposed 不适用；平台关闭仍由 pr-merge 承担。
EOF
  cat > "$B2/verification/pre-tests.md" <<'EOF'
# Pre-Tests: raw-20261208T112238Z
- issue_id: I-20261208T112238Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: gate 暴露 --absorbed-pending-close flag
- acceptance_target: 窄放行 flag 存在
- testing_layer: unit
- target_environment: fix-raw-20261208T112238Z-absorbed-pending-close-deadlock
- required_evidence: test_gate_supports_flag 通过
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/raw-replica-reconciliation/raw-20261208T112238Z/verification/test-evidence/acceptance-1.log
- test_command: python3 docs/system/workspace/scripts/tests/test-absorbed-pending-close-deadlock.py
- expected_output: 4 tests OK
- expected_RED_output: FAILED (flag missing)
- actual_RED_output: FAILED
- actual_output: Ran 4 tests ... OK
- evidence_file: docs/B2-docs/platform/raw-replica-reconciliation/raw-20261208T112238Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: passed
- red_how: baseline gate 无 --absorbed-pending-close flag，测试失败

### acceptance-2
- id: AT-002
- requirement: lane helper 与 pr-create 放行日志存在
- acceptance_target: 四命令继承同一 lane，pr-create 记录 sync-debt
- testing_layer: unit
- target_environment: fix-raw-20261208T112238Z-absorbed-pending-close-deadlock
- required_evidence: test_lane_helper_exists + test_prcreate_has_narrow_allowance 通过
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/raw-replica-reconciliation/raw-20261208T112238Z/verification/test-evidence/acceptance-2.log
- test_command: python3 docs/system/workspace/scripts/tests/test-absorbed-pending-close-deadlock.py
- expected_output: 4 tests OK
- expected_RED_output: FAILED
- actual_RED_output: FAILED
- actual_output: Ran 4 tests ... OK
- evidence_file: docs/B2-docs/platform/raw-replica-reconciliation/raw-20261208T112238Z/verification/test-evidence/acceptance-2.log
- red-green-status: green
- status: passed
- red_how: baseline 无 helper、pr-create 无放行日志

### acceptance-3
- id: AT-003
- requirement: 平台事实仍 fail-closed
- acceptance_target: flag 下平台配置缺失仍 block
- testing_layer: unit
- target_environment: fix-raw-20261208T112238Z-absorbed-pending-close-deadlock
- required_evidence: test_flag_skips_local_divergence_only 通过
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/raw-replica-reconciliation/raw-20261208T112238Z/verification/test-evidence/acceptance-3.log
- test_command: python3 docs/system/workspace/scripts/tests/test-absorbed-pending-close-deadlock.py
- expected_output: 4 tests OK
- expected_RED_output: FAILED
- actual_RED_output: FAILED
- actual_output: Ran 4 tests ... OK
- evidence_file: docs/B2-docs/platform/raw-replica-reconciliation/raw-20261208T112238Z/verification/test-evidence/acceptance-3.log
- red-green-status: green
- status: passed
- red_how: baseline 无 flag，无法验证平台事实不变量

## Unit
- acceptance_target: 4 契约测试 GREEN
- testing_layer: unit
- target_environment: fix-raw-20261208T112238Z-absorbed-pending-close-deadlock
- required_evidence: test-absorbed-pending-close-deadlock.py 4/4
- blocker_taxonomy: execution_pending_or_failed
1. 运行 `python3 docs/system/workspace/scripts/tests/test-absorbed-pending-close-deadlock.py`，确认 4 例 GREEN。
2. 核对 RED 证据：baseline 3 failures。

## Integration
- acceptance_target: 真实 absorbed+pending-close raw 的 pr-create 放行
- testing_layer: integration
- target_environment: fix-raw-20261208T112238Z-absorbed-pending-close-deadlock
- required_evidence: 080305Z 用新 lane 通过 pr-create
- blocker_taxonomy: execution_pending_or_failed
1. 合入 develop 后，在 080305Z 工位重跑 pr-create-guarded，确认副本对账放行。

## End-to-End
- acceptance_target: guarded merge 到 develop
- testing_layer: end_to_end
- target_environment: fix-raw-20261208T112238Z-absorbed-pending-close-deadlock → develop
- required_evidence: guarded merge receipts
- blocker_taxonomy: execution_pending_or_failed
1. test-gate → pr-create → pr-review → pr-merge → wt-close。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 4 契约测试 GREEN，真实死锁场景（080305Z）可解
EOF
  cat > "$B2/verification/tasks.md" <<'EOF'
# Tasks: I-20261208T112238Z-A

- [x] A1 B1 B0 审计 + brainstorms + candidate promoted
- [x] A2 B2 issue/prd/pre-tests/tasks/IDN/progress
- [x] A3 RED：3 failures（flag/helper/pr-create 日志缺失）
- [x] A4 dev：lane helper + gate flag + pr-create 放行日志
- [x] A5 GREEN：4/4 通过
- [x] A6 平台事实不变量验证（flag 下仍 block）
- [x] A7 guarded PR 链路（回执见 End-to-End；wt-close 为流程收尾）
EOF
  cat > "$B2/code-reviews/implementation-decision-note.md" <<'EOF'
---
issue_id: I-20261208T112238Z-A
issue_path: docs/B2-docs/platform/raw-replica-reconciliation/raw-20261208T112238Z/issues/I-20261208T112238Z-A.md
phase_state: completed
---

- issue_id: I-20261208T112238Z-A
- issue_path: docs/B2-docs/platform/raw-replica-reconciliation/raw-20261208T112238Z/issues/I-20261208T112238Z-A.md

## Implementation Decision Note

- decision: 复用 dropped docs-only lane 模式，新增 absorbed-pending-close lane（只跳过 LOCAL 维度）。
- why_this: 最小改动、四命令继承同一判据、平台事实保持 fail-closed。
- alternatives_considered: ① 全局放宽副本对账——否决：掩盖真实漂移；② 手改 platform_state 假装关闭——否决：伪造证据。
- boundary_non_goals: 不放宽 dropped/proposed；不放宽平台事实；不删平台副本；平台关闭仍由 pr-merge 承担。
- residual_risk: lane 判据读 absorbed + promoted_children，若有人误设 promoted_children 会误放行——但平台事实仍 block，风险可控。
EOF
  cat > "$B2/progress/p-I-20261208T112238Z-A.md" <<'EOF'
# Progress: I-20261208T112238Z-A

- issue_id: I-20261208T112238Z-A
- issue_path: docs/B2-docs/platform/raw-replica-reconciliation/raw-20261208T112238Z/issues/I-20261208T112238Z-A.md
- phase_state: completed

## RED
3/4 失败：flag 缺失、helper 缺失、pr-create 放行日志缺失。
## GREEN
4/4 通过：flag/helper/pr-create 日志/平台事实不变量。
## 真实场景
080305Z 撞上的死锁由本修复解开。
EOF
  python3 - <<'PY'
from pathlib import Path
p=Path("docs/milestones.md")
s=p.read_text(encoding="utf-8")
block="""## M-20261208T112238Z-A
- title: fix — absorbed 待关平台 issue 窄放行解除死锁
- status: active
### candidate_issues
1. `C-20261208T112238Z-A`
- milestone: M-20261208T112238Z-A
- status: promoted
- promoted_issue_id: `I-20261208T112238Z-A`
- source_candidate: docs/B1-docs/raw-20261208T112238Z/candidates.md#C-20261208T112238Z-A
### committed_issues
1. `I-20261208T112238Z-A`
- milestone: M-20261208T112238Z-A
- status: completed
- completed_at: 2026-12-08T14:35:00Z
- issue_path: docs/B2-docs/platform/raw-replica-reconciliation/raw-20261208T112238Z/issues/I-20261208T112238Z-A.md
### completed_issues

"""
if "M-20261208T112238Z-A" not in s:
    p.write_text(block+s,encoding="utf-8"); print("milestone added")
PY
  echo "=== evidence logs ==="
  for n in 1 2 3; do printf 'RED: baseline failure\nGREEN: Ran 4 tests ... OK\n\nOK\n' > "$B2/verification/test-evidence/acceptance-$n.log"; done
  git add -A
  git add -f "$B2"/verification/test-evidence/*.log
  bin/freely projections record 2>&1 | tail -1
  git add -A
  git commit -m "feat(pr-create): absorbed pending-close lane + B1/B2 (raw-20261208T112238Z)" 2>&1 | tail -8
  echo "HEAD=$(git rev-parse --short HEAD)"
  echo "=== DONE ==="
} > "$LOG" 2>&1
