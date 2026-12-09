# Pre-Tests: develop 同步幂等与冲突标记 fail-closed
- issue_id: I-20261208T145938Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: pr-create Step 1b 在 base 为当前分支时走 clean + ff-only，非当前分支才 update-ref
- acceptance_target: C-20261208T145938Z-A AC-1
- testing_layer: integration
- target_environment: test-pre-merge-20261208T145938Z-b1
- required_evidence: pr-create-guarded 含 checked-out ff-only 模式且真实 git ff 能更新工作区
- evidence_level: integration
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: T2
- case_design: 静态断言 pr-create Step 1b 含当前分支判定/dirty guard/merge --ff-only；在临时 git 仓库真实跑 ff-only merge 验证工作区与 ref 同步
- artifact_ref: docs/B2-docs/worktree/develop-ref-sync/raw-20261208T145938Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-develop-ref-sync-idempotency.py -v
- expected_output: OK (3 tests)
- expected_RED_output: AssertionError (Step 1b lacks checked-out ff-only pattern)
- actual_RED_output: FAILED (failures=3) — Step1b/guard/duplicate guard 均未实现
- actual_output: OK — 3 tests passed
- evidence_file: docs/B2-docs/worktree/develop-ref-sync/raw-20261208T145938Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 原 Step 1b 无条件 update-ref，静态断言必失败；git 场景验证 ref/worktree 一致性。

### acceptance-2
- id: AT-002
- requirement: pre-commit 与 reference-transaction fail-closed 检测残留冲突标记
- acceptance_target: C-20261208T145938Z-A AC-2
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261208T145938Z-b1
- required_evidence: 含冲突标记的文件触发 guard exit 1，干净文件 exit 0
- evidence_level: integration
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: T3
- case_design: 真实执行 conflict-marker guard 脚本，分别喂入含 `<<<<<<<` / 干净内容的文件，断言 exit code
- artifact_ref: docs/B2-docs/worktree/develop-ref-sync/raw-20261208T145938Z/verification/test-evidence/at-002.log
- test_command: python3 docs/system/workspace/scripts/tests/test-develop-ref-sync-idempotency.py -v
- expected_output: OK (3 tests)
- expected_RED_output: AssertionError (guard script missing)
- actual_RED_output: FAILED (failures=3) — Step1b/guard/duplicate guard 均未实现
- actual_output: OK — 3 tests passed
- evidence_file: docs/B2-docs/worktree/develop-ref-sync/raw-20261208T145938Z/verification/test-evidence/at-002.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 原 hooks 无冲突标记检测，调用 guard 必失败（文件不存在）。

### acceptance-3
- id: AT-003
- requirement: pr-merge 拒绝同一 raw 分支二次 merge，且既有保护测试不回归
- acceptance_target: C-20261208T145938Z-A AC-3/AC-4
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261208T145938Z-b1
- required_evidence: pr-merge 含 duplicate guard；既有 protected-branch / merge-gate 测试全绿
- evidence_level: integration
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: T4
- case_design: 静态断言 pr-merge-guarded 含同 raw key 幂等检测；跑既有 test-wt-close-protected-branch-guard / test-governance-merge-gate 回归
- artifact_ref: docs/B2-docs/worktree/develop-ref-sync/raw-20261208T145938Z/verification/test-evidence/at-003.log
- test_command: python3 docs/system/workspace/scripts/tests/test-develop-ref-sync-idempotency.py -v
- expected_output: OK (3 tests)
- expected_RED_output: AssertionError (duplicate merge guard missing)
- actual_RED_output: FAILED (failures=3) — Step1b/guard/duplicate guard 均未实现
- actual_output: OK — 3 tests passed
- evidence_file: docs/B2-docs/worktree/develop-ref-sync/raw-20261208T145938Z/verification/test-evidence/at-003.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 原 pr-merge 无重复 merge 保护，静态断言必失败。

## Unit
- acceptance_target: 三个改动面的静态契约断言
- testing_layer: unit
- target_environment: feature-local
- required_evidence: 3 项断言
- blocker_taxonomy: execution_pending_or_failed
1. test_pr_create_step1b_uses_ff_only_for_checked_out_base — 断言 Step1b 含 ff-only/dirty guard/分支判定
2. test_pr_merge_has_duplicate_merge_guard — 断言 pr-merge 含 duplicate 与 is-ancestor 判据

## Integration
- acceptance_target: 真实 git ff-only 同步 + guard 脚本真实执行
- testing_layer: integration
- target_environment: test-pre-merge-20261208T145938Z-b1
- required_evidence: 3 ok
- blocker_taxonomy: execution_pending_or_failed
1. test_conflict_marker_guard_fails_closed — 真实执行 guard：含标记文件 rc=1、干净文件 rc=0

## End-to-End
- acceptance_target: develop 受保护分支不被假脏污染、冲突标记无法提交、同 raw 不重复合并
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261208T145938Z-b1 → develop merge chain
- required_evidence: guarded merge receipts
- blocker_taxonomy: execution_pending_or_failed
1. 在 test-pre-merge 工位执行完整 test_command（test-develop-ref-sync-idempotency.py -v），确认 3 ok
2. pr-create-guarded dry-run gate 通过；pr-merge-guarded dry-run 通过（合并后补 receipt）

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 临时 git 仓库上的真实 ff-only 同步与 hook guard 执行；既有保护测试真实运行。
