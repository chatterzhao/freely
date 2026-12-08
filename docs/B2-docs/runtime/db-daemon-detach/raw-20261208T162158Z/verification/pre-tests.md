# Pre-Tests: db daemon 会话脱离
- issue_id: I-20261208T162158Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: 两处 daemon 启动用 setsid
- acceptance_target: AC-1/2
- testing_layer: unit
- target_environment: test-pre-merge-20261208T162158Z-db-daemon-detach
- required_evidence: unittest OK
- evidence_level: integration
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: S1
- case_design: 断言两处 setsid 启动与回退分支
- artifact_ref: docs/B2-docs/runtime/db-daemon-detach/raw-20261208T162158Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-db-daemon-detach.py -v
- expected_output: OK
- expected_RED_output: AssertionError
- actual_RED_output: RED confirmed
- actual_output: GREEN — 2 tests OK
- evidence_file: docs/B2-docs/runtime/db-daemon-detach/raw-20261208T162158Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 旧启动无 setsid，断言必失败。

## Unit
1. AT-001: 进程脱离契约。
- acceptance_target: daemon 生命周期
- testing_layer: unit
- target_environment: feature-local
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Integration
1. AT-001: 回退兼容。
- acceptance_target: 无 setsid 平台
- testing_layer: integration
- target_environment: test-pre-merge-20261208T162158Z-db-daemon-detach
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## End-to-End
1. AT-001: 调用方退出后 daemon 存活。
- acceptance_target: db 可用性
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261208T162158Z-db-daemon-detach
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Real-Environment
- real_environment_status: pass
- real_environment_reason: 契约测试验证两处启动点。
