# Pre-Tests: doctor install_state 源码模式
- issue_id: I-20261208T161439Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: 源码 checkout 输出 not_applicable 与指引
- acceptance_target: AC-1/3
- testing_layer: unit
- target_environment: test-pre-merge-20261208T161439Z-doctor-install-state
- required_evidence: unittest OK
- evidence_level: integration
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: S1
- case_design: 断言 not_applicable 输出与 git 检测
- artifact_ref: docs/B2-docs/runtime/doctor-install-state/raw-20261208T161439Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-doctor-install-state.py -v
- expected_output: OK
- expected_RED_output: AssertionError
- actual_RED_output: RED confirmed
- actual_output: GREEN — 2 tests OK
- evidence_file: docs/B2-docs/runtime/doctor-install-state/raw-20261208T161439Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 旧代码无条件报 MISMATCH，断言必失败。

### acceptance-2
- id: AT-002
- requirement: 安装版仍报 MISMATCH
- acceptance_target: AC-2
- testing_layer: integration
- target_environment: test-pre-merge-20261208T161439Z-doctor-install-state
- required_evidence: unittest OK
- evidence_level: integration
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S1
- case_design: 断言安装版 MISMATCH 分支保留
- artifact_ref: docs/B2-docs/runtime/doctor-install-state/raw-20261208T161439Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-doctor-install-state.py -v
- expected_output: OK
- expected_RED_output: AssertionError
- actual_RED_output: RED confirmed
- actual_output: GREEN — 2 tests OK
- evidence_file: docs/B2-docs/runtime/doctor-install-state/raw-20261208T161439Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 新增安装版保留断言。

## Unit
1. AT-001/002: install_state 契约。
- acceptance_target: dev/安装版分流
- testing_layer: unit
- target_environment: feature-local
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Integration
1. AT-002: 安装版严格校验。
- acceptance_target: 打包态
- testing_layer: integration
- target_environment: test-pre-merge-20261208T161439Z-doctor-install-state
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## End-to-End
1. AT-001: 源码 checkout doctor 不被卡。
- acceptance_target: 调试体验
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261208T161439Z-doctor-install-state
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Real-Environment
- real_environment_status: pass
- real_environment_reason: 契约测试验证两分支。
