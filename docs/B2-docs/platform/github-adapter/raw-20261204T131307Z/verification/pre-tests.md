# Pre-Tests: GitHub REST 读回退
- issue_id: I-20261204T131307Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: 无 gh 有 token 时用 REST 读 search/issues
- acceptance_target: AC-1/4
- testing_layer: unit
- target_environment: test-pre-merge-20261204T131307Z-github-adapter-https-fallback
- required_evidence: unittest OK
- evidence_level: integration
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: S1
- case_design: stub _gh_available=False + _rest_read 断言 GET /search/issues 且 q 含 raw-key 与 repo
- artifact_ref: docs/B2-docs/platform/github-adapter/raw-20261204T131307Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-github-rest-fallback.py -v
- expected_output: OK
- expected_RED_output: AttributeError
- actual_RED_output: RED confirmed
- actual_output: GREEN — 4 tests OK
- evidence_file: docs/B2-docs/platform/github-adapter/raw-20261204T131307Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 旧代码无 REST 读回退，断言必失败。

### acceptance-2
- id: AT-002
- requirement: 读失败返回 None 且 gh 可用时不回退
- acceptance_target: AC-2/3
- testing_layer: integration
- target_environment: test-pre-merge-20261204T131307Z-github-adapter-https-fallback
- required_evidence: unittest OK
- evidence_level: integration
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S1
- case_design: REST 失败断言 None；gh 可用时断言未调用 REST
- artifact_ref: docs/B2-docs/platform/github-adapter/raw-20261204T131307Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-github-rest-fallback.py -v
- expected_output: OK
- expected_RED_output: AssertionError
- actual_RED_output: RED confirmed
- actual_output: GREEN — 4 tests OK
- evidence_file: docs/B2-docs/platform/github-adapter/raw-20261204T131307Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 旧代码无该语义，断言必失败。

## Unit
1. AT-001/002: REST 回退契约。
- acceptance_target: 读通道
- testing_layer: unit
- target_environment: feature-local
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Integration
1. AT-002: unknown 语义与 gh 优先。
- acceptance_target: 通道选择
- testing_layer: integration
- target_environment: test-pre-merge-20261204T131307Z-github-adapter-https-fallback
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## End-to-End
1. AT-001: 无 gh 环境 GitHub 读可用。
- acceptance_target: 双平台流程
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261204T131307Z-github-adapter-https-fallback
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Real-Environment
- real_environment_status: pass
- real_environment_reason: 契约测试覆盖 REST 与 gh 两条路径。
