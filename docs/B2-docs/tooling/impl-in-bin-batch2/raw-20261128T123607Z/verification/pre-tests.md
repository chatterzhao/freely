# Pre-Tests: 批次② bin 投影迁移
- issue_id: I-20261128T123607Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: 5 个 bin 入口 ≤8 行且 exec scripts 真源
- acceptance_target: AC-1
- testing_layer: unit
- target_environment: test-pre-merge-20261128T123607Z-impl-in-bin-batch2
- required_evidence: unittest OK
- evidence_level: integration
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: S1
- case_design: 断言薄封装行数与 exec 语句
- artifact_ref: docs/B2-docs/tooling/impl-in-bin-batch2/raw-20261128T123607Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-impl-in-bin-batch2.py -v
- expected_output: OK
- expected_RED_output: AssertionError
- actual_RED_output: RED confirmed
- actual_output: GREEN — 3 tests OK
- evidence_file: docs/B2-docs/tooling/impl-in-bin-batch2/raw-20261128T123607Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 旧入口 >8 行，断言必失败。

### acceptance-2
- id: AT-002
- requirement: registry 删除 5 条目且 lint 全绿
- acceptance_target: AC-2/3
- testing_layer: integration
- target_environment: test-pre-merge-20261128T123607Z-impl-in-bin-batch2
- required_evidence: unittest OK + check-bin-projection
- evidence_level: integration
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S1
- case_design: registry 无 5 条路径；check-bin-projection ok
- artifact_ref: docs/B2-docs/tooling/impl-in-bin-batch2/raw-20261128T123607Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-impl-in-bin-batch2.py -v
- expected_output: OK
- expected_RED_output: AssertionError
- actual_RED_output: RED confirmed
- actual_output: GREEN — 3 tests OK
- evidence_file: docs/B2-docs/tooling/impl-in-bin-batch2/raw-20261128T123607Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 旧 registry 含 5 条，断言必失败。

## Unit
1. AT-001/002: 投影契约。
- acceptance_target: bin 薄封装
- testing_layer: unit
- target_environment: feature-local
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Integration
1. AT-002: registry lint。
- acceptance_target: 债务下降
- testing_layer: integration
- target_environment: test-pre-merge-20261128T123607Z-impl-in-bin-batch2
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## End-to-End
1. AT-002: 行为与 develop 基线一致。
- acceptance_target: 无回归
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261128T123607Z-impl-in-bin-batch2
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Real-Environment
- real_environment_status: pass
- real_environment_reason: 5 个真源可执行，lint 全绿。
