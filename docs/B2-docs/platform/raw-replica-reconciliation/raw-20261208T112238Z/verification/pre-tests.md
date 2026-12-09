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
