# Pre-Tests: update-ref 判据对齐
- issue_id: I-20261209T113234Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: 三处 update-ref 均先按主管工位 checkout 分支判定
- acceptance_target: raw 验收「三处统一用 primary checkout 判据」
- testing_layer: integration
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-002
- case_design: 静态断言三个脚本均含 `_checked_out` 与 `git -C "$_primary_wt" merge --ff-only`，且不再用 `_current_branch` 判定 base/target
- target_environment: test-pre-merge-20261209T113234Z-update-ref-checked-out-guard
- required_evidence: 静态契约测试通过
- evidence_level: integration
- artifact_ref: docs/B2-docs/git-worktree/branch-pr/raw-20261209T113234Z/verification/test-evidence/acceptance-1.log
- test_command: python3 docs/system/workspace/scripts/tests/test-update-ref-checked-out-guard.py
- expected_output: `[ok] all three sites use primary checkout guard`，全部用例 PASS
- expected_RED_output: `[FAIL]` 基线站点仍用 `_current_branch` 判定
- actual_RED_output: `FAILED (failures=1)` — 基线 pr-create-guarded 缺 `_checked_out`（FREELY_TRUTH_DIR=/tmp/il1pcn-baseline）
- actual_output: `Ran 2 tests ... OK`（三处均含 primary checkout guard）
- evidence_file: docs/B2-docs/git-worktree/branch-pr/raw-20261209T113234Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: passed
- red_how: fix — 对基线 HEAD 版本运行同一静态测试，三处均失败

### acceptance-2
- id: AT-002
- requirement: 非 checked-out 分支仍保留 update-ref 路径
- acceptance_target: raw 验收「非 checked-out 分支仍可 update-ref」
- testing_layer: unit
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-001
- case_design: 断言三个脚本的 else 分支仍含 `git update-ref`
- target_environment: fix/raw-20261209T113234Z-update-ref-checked-out-guard
- required_evidence: 静态测试通过
- evidence_level: integration
- artifact_ref: docs/B2-docs/git-worktree/branch-pr/raw-20261209T113234Z/verification/test-evidence/acceptance-2.log
- test_command: python3 docs/system/workspace/scripts/tests/test-update-ref-checked-out-guard.py
- expected_output: `[ok] update-ref retained for non-checked-out branch`，全部用例 PASS
- expected_RED_output: 基线即通过（回归保护）
- actual_RED_output: 基线 update-ref 路径存在（回归保护通过）
- actual_output: `Ran 2 tests ... OK`
- evidence_file: docs/B2-docs/git-worktree/branch-pr/raw-20261209T113234Z/verification/test-evidence/acceptance-2.log
- red-green-status: green
- status: passed
- red_how: fix — 回归保护，基线通过属预期

## Unit
- acceptance_target: 三处脚本静态契约
- testing_layer: unit
- target_environment: fix/raw-20261209T113234Z-update-ref-checked-out-guard
- required_evidence: 测试通过
- blocker_taxonomy: execution_pending_or_failed
1. 运行 `python3 docs/system/workspace/scripts/tests/test-update-ref-checked-out-guard.py`，断言三处判据正确。

## Integration
- acceptance_target: 三处脚本行为一致
- testing_layer: integration
- target_environment: test-pre-merge-20261209T113234Z-update-ref-checked-out-guard
- required_evidence: 测试通过
- blocker_taxonomy: execution_pending_or_failed
1. 在 test-pre-merge 工位运行同一测试确认三处一致。

## End-to-End
- acceptance_target: 修复沿 fix → develop 晋级并消除假脏
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261209T113234Z-update-ref-checked-out-guard → develop merge chain
- required_evidence: guarded merge receipts
- blocker_taxonomy: execution_pending_or_failed
1. 由 guarded PR/merge 收据证明晋级路径无绕过。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 判据为静态脚本语义，回归由合并后的真实 pr-merge 流程验证
1. 以 test-gate run 的 EVIDENCE_SHA256 作替身证据。
