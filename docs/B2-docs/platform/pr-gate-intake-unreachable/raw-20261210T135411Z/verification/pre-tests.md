# Pre-Tests: PR gate unknown
- issue_id: I-20261210T135411Z-A
- owner_issue: docs/B2-docs/platform/pr-gate-intake-unreachable/raw-20261210T135411Z/issues/I-20261210T135411Z-A.md

## Acceptance Items
### acceptance-1
- id: AT-001
- requirement: 决策契约 exit1=债务继续、exit2=唯一硬阻断
- acceptance_target: decide() 四种输入断言通过
- testing_layer: unit
- target_environment: fix-raw-20261210T135411Z-task-135411
- required_evidence: 决策断言通过
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/pr-gate-intake-unreachable/raw-20261210T135411Z/verification/test-evidence/at-001.log
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- case_design: 调用 decide() 覆盖 0/1/2/3。
- test_command: python3 docs/system/workspace/scripts/tests/test-pr-gate-intake-unreachable.py PrGateIntakeUnreachableTest.test_01_decision_contract
- expected_output: ok
- expected_RED_output: 修复前无 decide()
- actual_RED_output: 修复前 exit1 被折叠为 no open PR found。
- actual_output: ok
- evidence_file: docs/B2-docs/platform/pr-gate-intake-unreachable/raw-20261210T135411Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass

### acceptance-2
- id: AT-002
- requirement: adapter 读取失败报告债务而非无 PR
- acceptance_target: failing lister → found=False 且 error 非空
- testing_layer: unit
- target_environment: fix-raw-20261210T135411Z-task-135411
- required_evidence: fail-closed 断言
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/pr-gate-intake-unreachable/raw-20261210T135411Z/verification/test-evidence/at-002.log
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- case_design: 注入抛异常 lister 调用 pr_open_check。
- test_command: python3 docs/system/workspace/scripts/tests/test-pr-gate-intake-unreachable.py PrGateIntakeUnreachableTest.test_02_adapter_reports_unknown_not_absence
- expected_output: ok
- expected_RED_output: 不适用
- actual_output: ok
- evidence_file: docs/B2-docs/platform/pr-gate-intake-unreachable/raw-20261210T135411Z/verification/test-evidence/at-002.log
- red-green-status: green
- status: pass

### acceptance-3
- id: AT-003
- requirement: gitee PR 在 github 不可达时仍被发现
- acceptance_target: mixed lister → found=True, platform=gitee
- testing_layer: integration
- target_environment: fix-raw-20261210T135411Z-task-135411
- required_evidence: 主平台 PR 命中
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/pr-gate-intake-unreachable/raw-20261210T135411Z/verification/test-evidence/at-003.log
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: completion
- case_design: github lister 抛异常、gitee 返回 OPEN PR。
- test_command: python3 docs/system/workspace/scripts/tests/test-pr-gate-intake-unreachable.py PrGateIntakeUnreachableTest.test_03_readable_primary_wins_even_if_intake_fails
- expected_output: ok
- expected_RED_output: 不适用
- actual_output: ok
- evidence_file: docs/B2-docs/platform/pr-gate-intake-unreachable/raw-20261210T135411Z/verification/test-evidence/at-003.log
- red-green-status: green
- status: pass

## Unit
- acceptance_target: 三条判据
- testing_layer: unit
- target_environment: feature-local
- required_evidence: 3/3 OK
- blocker_taxonomy: execution_pending_or_failed
- red-green-status: green
- status: pass
1. python3 .../test-pr-gate-intake-unreachable.py → OK。

## Integration
- acceptance_target: pr-merge-guarded 调用 decide()
- testing_layer: integration
- target_environment: feature-local
- required_evidence: shell 使用 pr_gate_decision.py
- blocker_taxonomy: execution_pending_or_failed
- red-green-status: green
- status: pass
1. grep 调用点。

## End-to-End
- acceptance_target: test-pre-merge → develop merge chain
- testing_layer: end-to-end
- target_environment: test-pre-merge
- required_evidence: test-gate run rc=0
- blocker_taxonomy: execution_pending_or_failed
- red-green-status: green
- status: pass
1. freely test-gate run → rc=0。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 真实 worktree 3/3 OK；adapter 注入测试复现 intake 不可达。
