# Pre-Tests: pre-commit dedicated helper
- issue_id: I-20261210T080507Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: worktree-common.sh 定义 dedicated helper 且排除 primary worktree
- acceptance_target: raw 验收「定义 freely_wt_existing_dedicated_for_branch」
- testing_layer: integration
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-002
- case_design: source worktree-common.sh 后调用函数，对 primary worktree 检出的 develop 返回空
- target_environment: test-pre-merge-20261210T080507Z-precommit-dedicated-helper
- required_evidence: 单测通过
- evidence_level: integration
- artifact_ref: docs/B2-docs/hooks/protected-branch/raw-20261210T080507Z/verification/test-evidence/acceptance-1.log
- test_command: python3 docs/system/workspace/scripts/tests/test-precommit-dedicated-helper.py
- expected_output: `[ok] dedicated helper defined and excludes primary`，全部用例 PASS
- expected_RED_output: `[FAIL]` 基线未定义该函数
- actual_RED_output: `[FAIL]` 基线未定义 `freely_wt_existing_dedicated_for_branch`
- actual_output: `Ran 2 tests ... OK`
- evidence_file: docs/B2-docs/hooks/protected-branch/raw-20261210T080507Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: passed
- red_how: fix — 基线 source 后调用报未定义

### acceptance-2
- id: AT-002
- requirement: guarded merge handshake 路径仍在 pre-commit
- acceptance_target: raw 验收「guarded merge 不受影响」
- testing_layer: unit
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-001
- case_design: 断言 pre-commit.sh 含 FREELY_GUARDED_MERGE_COMPLETION 早退与 MERGE_HEAD 检查
- target_environment: fix/raw-20261210T080507Z-precommit-dedicated-helper
- required_evidence: 测试通过
- evidence_level: integration
- artifact_ref: docs/B2-docs/hooks/protected-branch/raw-20261210T080507Z/verification/test-evidence/acceptance-2.log
- test_command: python3 docs/system/workspace/scripts/tests/test-precommit-dedicated-helper.py
- expected_output: `[ok] guarded merge path intact`，全部用例 PASS
- expected_RED_output: 基线即通过（回归保护）
- actual_RED_output: 基线即通过（回归保护）
- actual_output: `Ran 2 tests ... OK`
- evidence_file: docs/B2-docs/hooks/protected-branch/raw-20261210T080507Z/verification/test-evidence/acceptance-2.log
- red-green-status: green
- status: passed
- red_how: fix — 回归保护，基线通过属预期

## Unit
- acceptance_target: helper 定义与语义
- testing_layer: unit
- target_environment: fix/raw-20261210T080507Z-precommit-dedicated-helper
- required_evidence: 测试通过
- blocker_taxonomy: execution_pending_or_failed
1. 运行 `python3 docs/system/workspace/scripts/tests/test-precommit-dedicated-helper.py`。

## Integration
- acceptance_target: pre-commit 对 develop 手提交给出宪法指引
- testing_layer: integration
- target_environment: test-pre-merge-20261210T080507Z-precommit-dedicated-helper
- required_evidence: 测试通过
- blocker_taxonomy: execution_pending_or_failed
1. 在 test 工位运行同一测试确认门禁路径完整。

## End-to-End
- acceptance_target: 修复沿 fix → develop 晋级
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261210T080507Z-precommit-dedicated-helper → develop merge chain
- required_evidence: guarded merge receipts
- blocker_taxonomy: execution_pending_or_failed
1. 由 guarded PR/merge 收据证明晋级路径无绕过。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 门禁语义为静态/脚本行为，以测试与 guarded merge 收据为证据
1. 以 test-gate run 的 EVIDENCE_SHA256 作替身证据。
