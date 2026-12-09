# Pre-Tests: 命令 manifest
- issue_id: I-20261104T080251Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: 每个 bin 入口有 manifest
- acceptance_target: AC-1
- testing_layer: unit
- target_environment: test-pre-merge-20261104T080251Z-command-manifest
- required_evidence: unittest OK
- evidence_level: integration
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: S1
- case_design: coverage manifest_percent=100 且 missing=[]
- artifact_ref: docs/B2-docs/tooling/command-manifest/raw-20261104T080251Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-command-manifest.py -v
- expected_output: OK
- expected_RED_output: AttributeError
- actual_RED_output: RED confirmed
- actual_output: GREEN — 3 tests OK
- evidence_file: docs/B2-docs/tooling/command-manifest/raw-20261104T080251Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 旧仓库无 manifest 模块，断言必失败。

### acceptance-2
- id: AT-002
- requirement: 高危命令 audited 且 freely commands 可用
- acceptance_target: AC-2/3
- testing_layer: integration
- target_environment: test-pre-merge-20261104T080251Z-command-manifest
- required_evidence: unittest OK + CLI JSON
- evidence_level: integration
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S1
- case_design: 3 个高危 manifest audit_status=audited，CLI 输出 coverage 区分两类覆盖
- artifact_ref: docs/B2-docs/tooling/command-manifest/raw-20261104T080251Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-command-manifest.py -v
- expected_output: OK
- expected_RED_output: AssertionError
- actual_RED_output: RED confirmed
- actual_output: GREEN — 3 tests OK
- evidence_file: docs/B2-docs/tooling/command-manifest/raw-20261104T080251Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 旧仓库无 manifest 字段，断言必失败。

## Unit
1. AT-001/002: manifest 契约。
- acceptance_target: 覆盖率与字段
- testing_layer: unit
- target_environment: feature-local
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Integration
1. AT-002: CLI 覆盖。
- acceptance_target: freely commands
- testing_layer: integration
- target_environment: test-pre-merge-20261104T080251Z-command-manifest
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## End-to-End
1. AT-002: 副作用可审计。
- acceptance_target: 跨命令一致性
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261104T080251Z-command-manifest
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Real-Environment
- real_environment_status: pass
- real_environment_reason: 104 入口真实枚举，3 高危命令人工审计。
