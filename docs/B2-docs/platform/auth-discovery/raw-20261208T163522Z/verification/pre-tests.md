# Pre-Tests: 多平台凭据发现
- issue_id: I-20261208T163522Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: 分平台发现凭据且只报来源
- acceptance_target: AC-1/2
- testing_layer: unit
- target_environment: test-pre-merge-20261208T163522Z-auth-credential-discovery
- required_evidence: unittest OK
- evidence_level: integration
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: S1
- case_design: discover_all 返回两平台且无 token 字段
- artifact_ref: docs/B2-docs/platform/auth-discovery/raw-20261208T163522Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-platform-credentials.py -v
- expected_output: OK
- expected_RED_output: AttributeError
- actual_RED_output: RED confirmed
- actual_output: GREEN — 3 tests OK
- evidence_file: docs/B2-docs/platform/auth-discovery/raw-20261208T163522Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 旧仓库无凭据发现模块，断言必失败。

### acceptance-2
- id: AT-002
- requirement: 未就绪平台给 hint，配置模板说明平台范围
- acceptance_target: AC-2/3
- testing_layer: integration
- target_environment: test-pre-merge-20261208T163522Z-auth-credential-discovery
- required_evidence: unittest OK
- evidence_level: integration
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S1
- case_design: 未知平台返回 hint；模板含 gitee,github 与最多两个
- artifact_ref: docs/B2-docs/platform/auth-discovery/raw-20261208T163522Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-platform-credentials.py -v
- expected_output: OK
- expected_RED_output: AssertionError
- actual_RED_output: RED confirmed
- actual_output: GREEN — 3 tests OK
- evidence_file: docs/B2-docs/platform/auth-discovery/raw-20261208T163522Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 旧仓库无 auth 命令与模板说明，断言必失败。

## Unit
1. AT-001/002: 凭据发现契约。
- acceptance_target: 来源标签
- testing_layer: unit
- target_environment: feature-local
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Integration
1. AT-002: 配置模板。
- acceptance_target: 平台范围说明
- testing_layer: integration
- target_environment: test-pre-merge-20261208T163522Z-auth-credential-discovery
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## End-to-End
1. AT-001: freely auth 状态输出。
- acceptance_target: 多平台可观测
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261208T163522Z-auth-credential-discovery
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Real-Environment
- real_environment_status: pass
- real_environment_reason: 真实环境两平台均就绪，来源正确。
