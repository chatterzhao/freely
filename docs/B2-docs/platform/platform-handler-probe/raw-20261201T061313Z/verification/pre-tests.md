# Pre-Tests: 平台配置漂移 fail-closed
- issue_id: I-20261201T061313Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: git remotes 中未配置平台导致 close 检查 fail-closed
- acceptance_target: 不再出现平台状态自我认证
- surface_kind: end_to_end
- target_lane: feature-local
- promotion_gate: completion
- testing_layer: end-to-end
- target_environment: 隔离 env（configured=[gitee], remotes=[github,gitee]）
- required_evidence: 2 ok / 0 failed
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/platform-handler-probe/raw-20261201T061313Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-platform-drift-close.py
- expected_output: SUMMARY: 2 ok, 0 failed
- expected_RED_output: SUMMARY: 0 ok, 2 failed
- actual_RED_output: SUMMARY: 0 ok, 2 failed（基线未检查未配置平台）
- actual_output: SUMMARY: 2 ok, 0 failed
- evidence_file: docs/B2-docs/platform/platform-handler-probe/raw-20261201T061313Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: passed
- blocker: ""
- task_refs: T1
- case_design: 动态 mock configured_platforms=[gitee], detected_git_remote_platforms=[github,gitee]，断言 ok=false 且 degraded 含 github
- red_how: fix — 基线不检查，必 RED。

## Unit
- acceptance_target: 漂移检测契约
- testing_layer: unit
- target_environment: test-pre-merge 工位
- required_evidence: unit 1 ok
- blocker_taxonomy: execution_pending_or_failed
1. bash docs/system/workspace/scripts/tests/unit/t-platform-drift-close-01.sh

## Integration
- acceptance_target: close 检查 fail-closed
- testing_layer: integration
- target_environment: test-pre-merge 工位
- required_evidence: 2 ok
- blocker_taxonomy: execution_pending_or_failed
1. python3 docs/system/workspace/scripts/tests/test-platform-drift-close.py

## End-to-End
- acceptance_target: 单平台配置不再自我认证
- testing_layer: end-to-end
- target_environment: 隔离 env
- required_evidence: 检测通过
- blocker_taxonomy: execution_pending_or_failed
1. grep -n 'detected_git_remote_platforms' docs/system/workspace/scripts/sync/platform-adapter.py

## Real-Environment
- real_environment_status: pass
- real_environment_reason: test-pre-merge 工位绑定 HEAD 执行测试全绿。
