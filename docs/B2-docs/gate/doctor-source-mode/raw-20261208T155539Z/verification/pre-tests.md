# Pre-Tests: doctor 源码模式豁免
- issue_id: I-20261208T155539Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: 源码模式 check_state 返回 ok
- acceptance_target: doctor 不再误报 MISMATCH
- surface_kind: end_to_end
- target_lane: feature-local
- promotion_gate: completion
- testing_layer: end-to-end
- target_environment: 隔离 python
- required_evidence: 2 ok / 0 failed
- evidence_level: integration
- artifact_ref: docs/B2-docs/gate/doctor-source-mode/raw-20261208T155539Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-doctor-source-mode.py
- expected_output: SUMMARY: 2 ok, 0 failed
- expected_RED_output: SUMMARY: 0 ok, 2 failed
- actual_RED_output: SUMMARY: 0 ok, 2 failed（基线无源码模式判定）
- actual_output: SUMMARY: 2 ok, 0 failed
- evidence_file: docs/B2-docs/gate/doctor-source-mode/raw-20261208T155539Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: passed
- blocker: ""
- task_refs: T1
- case_design: 断言源码模式 ok/mode=source，安装模式仍可见 MISMATCH 逻辑
- red_how: fix — 基线无豁免，必 RED。

## Unit
- acceptance_target: 源码模式判定
- testing_layer: unit
- target_environment: test-pre-merge 工位
- required_evidence: unit 1 ok
- blocker_taxonomy: execution_pending_or_failed
1. bash docs/system/workspace/scripts/tests/unit/t-doctor-source-mode-01.sh

## Integration
- acceptance_target: check_state 契约
- testing_layer: integration
- target_environment: test-pre-merge 工位
- required_evidence: 2 ok
- blocker_taxonomy: execution_pending_or_failed
1. python3 docs/system/workspace/scripts/tests/test-doctor-source-mode.py

## End-to-End
- acceptance_target: doctor 无误报
- testing_layer: end-to-end
- target_environment: 静态检查
- required_evidence: mode=source
- blocker_taxonomy: execution_pending_or_failed
1. grep -n 'mode.*source' docs/system/workspace/scripts/quality/install_state.py

## Real-Environment
- real_environment_status: pass
- real_environment_reason: test-pre-merge 工位绑定 HEAD 执行测试全绿。
