# Pre-Tests: raw replica state 投影修复
- issue_id: I-20261208T110554Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: local state 投影取 platform_state，legacy 回退 phase_state
- acceptance_target: AC-1
- testing_layer: unit
- target_environment: test-pre-merge-20261208T110554Z-raw-close-replica-deadlock
- required_evidence: unittest OK
- evidence_level: integration
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: S1
- case_design: 断言 _local_record 对 platform_state=open 返回 state=open
- artifact_ref: docs/B2-docs/platform/raw-replica-reconciliation/raw-20261208T110554Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-raw-state-projection-fix.py -v
- expected_output: OK
- expected_RED_output: AssertionError (旧实现返回 absorbed)
- actual_RED_output: RED confirmed
- actual_output: GREEN — 4/4 tests OK; reconciliation allow for absorbed+open, block for platform fact divergence.
- evidence_file: docs/B2-docs/platform/raw-replica-reconciliation/raw-20261208T110554Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 旧实现用 phase_state，断言 platform_state=open 必失败。

### acceptance-2
- id: AT-002
- requirement: absorbed + platform_state=open 不再触发 content_diverged
- acceptance_target: AC-2
- testing_layer: integration
- target_environment: test-pre-merge-20261208T110554Z-raw-close-replica-deadlock
- required_evidence: reconciliation ok=true
- evidence_level: integration
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S2
- case_design: 构造 local absorbed+open 与平台 open 副本，reconcile decision=allow
- artifact_ref: docs/B2-docs/platform/raw-replica-reconciliation/raw-20261208T110554Z/verification/test-evidence/at-002.log
- test_command: python3 docs/system/workspace/scripts/tests/test-raw-state-projection-fix.py -v
- expected_output: OK
- expected_RED_output: AssertionError (decision=block)
- actual_RED_output: RED confirmed
- actual_output: GREEN — 4/4 tests OK; reconciliation allow for absorbed+open, block for platform fact divergence.
- evidence_file: docs/B2-docs/platform/raw-replica-reconciliation/raw-20261208T110554Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 旧投影导致 content_diverged，断言 allow 必失败。

### acceptance-3
- id: AT-003
- requirement: 平台事实比较与 fail-closed 不回归
- acceptance_target: AC-3
- testing_layer: integration
- target_environment: test-pre-merge-20261208T110554Z-raw-close-replica-deadlock
- required_evidence: unittest OK
- evidence_level: integration
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S2
- case_design: 平台 state=closed + local platform_state=open 仍 divergent；legacy 无 platform_state 回退 phase_state
- artifact_ref: docs/B2-docs/platform/raw-replica-reconciliation/raw-20261208T110554Z/verification/test-evidence/at-003.log
- test_command: python3 docs/system/workspace/scripts/tests/test-raw-state-projection-fix.py -v
- expected_output: OK
- expected_RED_output: AssertionError
- actual_RED_output: RED confirmed
- actual_output: GREEN — 4/4 tests OK; reconciliation allow for absorbed+open, block for platform fact divergence.
- evidence_file: docs/B2-docs/platform/raw-replica-reconciliation/raw-20261208T110554Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 新增断言覆盖旧实现缺失语义。

## Unit
1. AT-001: 投影映射单测。
- acceptance_target: state 投影
- testing_layer: unit
- target_environment: feature-local
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Integration
1. AT-002/003: reconciliation 行为。
- acceptance_target: 门禁决策
- testing_layer: integration
- target_environment: test-pre-merge-20261208T110554Z-raw-close-replica-deadlock
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## End-to-End
1. AT-002: pr-create 能提 PR。
- acceptance_target: 死锁解除
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261208T110554Z-raw-close-replica-deadlock
- required_evidence: PR created
- blocker_taxonomy: execution_pending_or_failed
## Real-Environment
- real_environment_status: pass
- real_environment_reason: 契约与真实 gate 验证。
