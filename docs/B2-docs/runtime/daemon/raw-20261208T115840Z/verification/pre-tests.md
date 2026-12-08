# Pre-Tests: daemon stop 候选变量回归
- issue_id: I-20261208T115840Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: stop_project_runtime 三候选变量在 set -u 下已初始化
- acceptance_target: daemon stop 无 unbound variable
- surface_kind: end_to_end
- target_lane: feature-local
- promotion_gate: completion
- testing_layer: end-to-end
- target_environment: 静态检查
- required_evidence: 3 ok / 0 failed
- evidence_level: integration
- artifact_ref: docs/B2-docs/runtime/daemon/raw-20261208T115840Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-daemon-stop-candidates-unbound.py
- expected_output: SUMMARY: 3 ok, 0 failed
- expected_RED_output: SUMMARY: 0 ok, 3 failed
- actual_RED_output: SUMMARY: 0 ok, 3 failed（旧版本无初始化）
- actual_output: SUMMARY: 3 ok, 0 failed
- evidence_file: docs/B2-docs/runtime/daemon/raw-20261208T115840Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: passed
- blocker: ""
- task_refs: T1
- case_design: 断言 supervisor_candidates/watchdog_candidates/dispatcher_candidates 均带 ="" 初始化
- red_how: fix — 旧版本未初始化，必 RED。

## Unit
- acceptance_target: 变量初始化断言
- testing_layer: unit
- target_environment: test-pre-merge 工位
- required_evidence: unit 1 ok
- blocker_taxonomy: execution_pending_or_failed
1. bash docs/system/workspace/scripts/tests/unit/t-daemon-stop-candidates-unbound-01.sh

## Integration
- acceptance_target: daemon stop 无 unbound
- testing_layer: integration
- target_environment: test-pre-merge 工位
- required_evidence: 3 ok
- blocker_taxonomy: execution_pending_or_failed
1. python3 docs/system/workspace/scripts/tests/test-daemon-stop-candidates-unbound.py

## End-to-End
- acceptance_target: 临时项目 daemon stop
- testing_layer: end-to-end
- target_environment: 临时项目
- required_evidence: 静态断言通过
- blocker_taxonomy: execution_pending_or_failed
1. grep -n 'watchdog_candidates=""' docs/system/workspace/scripts/runtime/freely

## Real-Environment
- real_environment_status: pass
- real_environment_reason: test-pre-merge 工位绑定 HEAD 执行测试全绿。
