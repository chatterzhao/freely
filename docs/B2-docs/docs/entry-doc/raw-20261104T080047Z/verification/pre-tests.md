# Pre-Tests: 收敛入口文档链路
- issue_id: I-20261104T080047Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: QUICKSTART ≤80 行覆盖四件事且任务序列 ≤10 行
- acceptance_target: AC-1/2
- testing_layer: unit
- target_environment: test-pre-merge-20261104T080047Z-entry-doc-convergence
- required_evidence: unittest OK
- evidence_level: integration
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: S1
- case_design: 断言入口四标题 + 行数 ≤80
- artifact_ref: docs/B2-docs/docs/entry-doc/raw-20261104T080047Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-entry-doc.py -v
- expected_output: OK
- expected_RED_output: FileNotFoundError
- actual_RED_output: RED confirmed
- actual_output: GREEN — 2 tests OK
- evidence_file: docs/B2-docs/docs/entry-doc/raw-20261104T080047Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 旧仓库无 QUICKSTART，断言必失败。

### acceptance-2
- id: AT-002
- requirement: 入口链接全部有效
- acceptance_target: AC-3
- testing_layer: integration
- target_environment: test-pre-merge-20261104T080047Z-entry-doc-convergence
- required_evidence: unittest OK
- evidence_level: integration
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S1
- case_design: check() broken=[] 且 ok=true
- artifact_ref: docs/B2-docs/docs/entry-doc/raw-20261104T080047Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-entry-doc.py -v
- expected_output: OK
- expected_RED_output: AssertionError
- actual_RED_output: RED confirmed
- actual_output: GREEN — 2 tests OK
- evidence_file: docs/B2-docs/docs/entry-doc/raw-20261104T080047Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 旧仓库无 checker，断言必失败。

## Unit
1. AT-001/002: 入口文档契约。
- acceptance_target: 首跳入口
- testing_layer: unit
- target_environment: feature-local
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Integration
1. AT-002: 链接检查。
- acceptance_target: 文档有效性
- testing_layer: integration
- target_environment: test-pre-merge-20261104T080047Z-entry-doc-convergence
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## End-to-End
1. AT-001: 3 次工具调用内确定下一步。
- acceptance_target: 首跳成本
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261104T080047Z-entry-doc-convergence
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Real-Environment
- real_environment_status: pass
- real_environment_reason: 43 行入口，8 个链接真实存在。
