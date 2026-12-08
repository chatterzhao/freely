# Pre-Tests: gitee search 测试同步
- issue_id: I-20261208T115303Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: test-gitee-issue-search.py 断言 open/closed 且全绿
- acceptance_target: AC-1/3
- testing_layer: unit
- target_environment: test-pre-merge-20261208T115303Z-gitee-search-test-sync
- required_evidence: unittest OK
- evidence_level: integration
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: S1
- case_design: 运行 test-gitee-issue-search.py，17 tests OK
- artifact_ref: docs/B2-docs/platform/gitee-search-known-id/raw-20261208T115303Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-gitee-issue-search.py -v
- expected_output: OK
- expected_RED_output: AssertionError (state all)
- actual_RED_output: RED confirmed — 17 tests / 1 failure
- actual_output: GREEN — 17 tests OK
- evidence_file: docs/B2-docs/platform/gitee-search-known-id/raw-20261208T115303Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — develop 上旧测试断言 state=all，执行失败。

### acceptance-2
- id: AT-002
- requirement: test-gitee-search-state-all-fix.py 纳入并全绿
- acceptance_target: AC-2/3
- testing_layer: integration
- target_environment: test-pre-merge-20261208T115303Z-gitee-search-test-sync
- required_evidence: unittest OK
- evidence_level: integration
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S1
- case_design: 运行新契约测试，5 tests OK
- artifact_ref: docs/B2-docs/platform/gitee-search-known-id/raw-20261208T115303Z/verification/test-evidence/at-002.log
- test_command: python3 docs/system/workspace/scripts/tests/test-gitee-search-state-all-fix.py -v
- expected_output: OK
- expected_RED_output: file not found
- actual_RED_output: RED confirmed — file absent on develop
- actual_output: GREEN — 5 tests OK
- evidence_file: docs/B2-docs/platform/gitee-search-known-id/raw-20261208T115303Z/verification/test-evidence/at-002.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — develop 上该文件不存在，测试无法运行。

## Unit
1. AT-001: 契约测试同步。
- acceptance_target: 测试同步
- testing_layer: unit
- target_environment: feature-local
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Integration
1. AT-002: 新测试纳入。
- acceptance_target: CI 一致
- testing_layer: integration
- target_environment: test-pre-merge-20261208T115303Z-gitee-search-test-sync
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## End-to-End
1. AT-001/002: develop 全绿。
- acceptance_target: CI
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261208T115303Z-gitee-search-test-sync
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Real-Environment
- real_environment_status: pass
- real_environment_reason: develop 实测原测试 RED，修复后 GREEN。
