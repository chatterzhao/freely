# Pre-Tests: doc schema 真源
- issue_id: I-20261104T080236Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: pre-tests.yaml 存在且 gate 从它加载枚举
- acceptance_target: AC-1
- testing_layer: unit
- target_environment: test-pre-merge-20261104T080236Z-schema-from-gate-constants
- required_evidence: unittest OK
- evidence_level: integration
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: S1
- case_design: 断言 schema 枚举与 gate import 语句
- artifact_ref: docs/B2-docs/tooling/doc-schema/raw-20261104T080236Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-doc-schema.py -v
- expected_output: OK
- expected_RED_output: FileNotFoundError
- actual_RED_output: RED confirmed
- actual_output: GREEN — 4 tests OK
- evidence_file: docs/B2-docs/tooling/doc-schema/raw-20261104T080236Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 旧仓库无 schema 文件，断言必失败。

### acceptance-2
- id: AT-002
- requirement: docs validate 批量校验且不阻塞
- acceptance_target: AC-2/3
- testing_layer: integration
- target_environment: test-pre-merge-20261104T080236Z-schema-from-gate-constants
- required_evidence: unittest OK + CLI JSON
- evidence_level: integration
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S1
- case_design: CLI 输出 total/passed/failed 且 rc=0（基线模式）
- artifact_ref: docs/B2-docs/tooling/doc-schema/raw-20261104T080236Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-doc-schema.py -v
- expected_output: OK
- expected_RED_output: AssertionError
- actual_RED_output: RED confirmed
- actual_output: GREEN — 4 tests OK; 658 instances validated
- evidence_file: docs/B2-docs/tooling/doc-schema/raw-20261104T080236Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 旧仓库无 CLI，断言必失败。

## Unit
1. AT-001/002: schema 契约。
- acceptance_target: 真源与校验
- testing_layer: unit
- target_environment: feature-local
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Integration
1. AT-002: gate 加载。
- acceptance_target: 枚举一致性
- testing_layer: integration
- target_environment: test-pre-merge-20261104T080236Z-schema-from-gate-constants
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## End-to-End
1. AT-002: 批量校验 658 份。
- acceptance_target: 历史文档基线
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261104T080236Z-schema-from-gate-constants
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Real-Environment
- real_environment_status: pass
- real_environment_reason: 真实扫描 658 份 pre-tests，全通过。
