# Pre-Tests: init 同步运行时工具
- issue_id: I-20261208T160811Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: init 同步 bin/scripts/agents 三目录
- acceptance_target: AC-1/2
- testing_layer: unit
- target_environment: test-pre-merge-20261208T160811Z-init-sync-bin-scripts
- required_evidence: unittest OK
- evidence_level: integration
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: S1
- case_design: 断言三目录列表与 cp -R
- artifact_ref: docs/B2-docs/runtime/init-runtime-sync/raw-20261208T160811Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-init-sync-runtime.py -v
- expected_output: OK
- expected_RED_output: AssertionError
- actual_RED_output: RED confirmed
- actual_output: GREEN — 2 tests OK
- evidence_file: docs/B2-docs/runtime/init-runtime-sync/raw-20261208T160811Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 旧同步清单无三目录，断言必失败。

## Unit
1. AT-001: 同步契约。
- acceptance_target: 运行时目录
- testing_layer: unit
- target_environment: feature-local
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Integration
1. AT-001: 身份解析可用性。
- acceptance_target: doctor
- testing_layer: integration
- target_environment: test-pre-merge-20261208T160811Z-init-sync-bin-scripts
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## End-to-End
1. AT-001: 新项目 init 后 doctor 可用。
- acceptance_target: bootstrap
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261208T160811Z-init-sync-bin-scripts
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Real-Environment
- real_environment_status: pass
- real_environment_reason: 契约测试验证同步清单与 self-host 短路。
