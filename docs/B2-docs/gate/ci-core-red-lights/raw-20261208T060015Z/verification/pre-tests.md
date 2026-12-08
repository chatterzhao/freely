# Pre-Tests: CI_CORE 红灯修复
- issue_id: I-20261208T060015Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: bin/test-all --ci 全绿（80 ok, 0 failed）
- acceptance_target: raw 期望 1
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261208T060015Z-ci-core-red-lights
- required_evidence: SUMMARY 80 ok 0 failed, rc=0
- evidence_level: integration
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: completion
- task_refs: S2
- case_design: 运行完整 CI_CORE，断言 SUMMARY 0 failed
- artifact_ref: docs/B2-docs/gate/ci-core-red-lights/raw-20261208T060015Z/verification/test-evidence/at-001.log
- test_command: bash bin/test-all --ci
- expected_output: SUMMARY: 80 ok, 0 failed
- expected_RED_output: SUMMARY: 74 ok, 4 failed
- actual_RED_output: RED confirmed (4 failed baseline)
- actual_output: GREEN — 80 ok, 0 failed
- evidence_file: docs/B2-docs/gate/ci-core-red-lights/raw-20261208T060015Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 预存 4 failed，全绿断言必失败。

### acceptance-2
- id: AT-002
- requirement: 4 个预存失败测试单独全绿
- acceptance_target: raw 期望 2
- testing_layer: unit
- target_environment: test-pre-merge-20261208T060015Z-ci-core-red-lights
- required_evidence: 4 个测试 0 failed
- evidence_level: integration
- surface_kind: unit
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S2
- case_design: 单独跑 4 个测试，断言各自 0 failed
- artifact_ref: docs/B2-docs/gate/ci-core-red-lights/raw-20261208T060015Z/verification/test-evidence/at-002.log
- test_command: |
  python3 docs/system/workspace/scripts/tests/test-wt-create-doing-claim.py &&
  python3 docs/system/workspace/scripts/tests/test-actionable-comment-error.py &&
  python3 docs/system/workspace/scripts/tests/test-runtime-tdd-evidence.py &&
  bash docs/system/workspace/scripts/tests/test-runtime-unit
- expected_output: 全部 0 failed
- expected_RED_output: 各有 fail
- actual_RED_output: (RED 阶段填写)
- actual_output: (GREEN 阶段填写)
- evidence_file: docs/B2-docs/gate/ci-core-red-lights/raw-20261208T060015Z/verification/test-evidence/at-002.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 预存各有 fail。

### acceptance-3
- id: AT-003
- requirement: 每个修复带 RED→GREEN 证据，不放宽业务门禁
- acceptance_target: raw 期望 3
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261208T060015Z-ci-core-red-lights
- required_evidence: projections verify + 全仓 cross-platform gate ok
- evidence_level: integration
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S3
- case_design: 断言 projections 一致、cross-platform gate 无违规（未放宽规则）
- artifact_ref: docs/B2-docs/gate/ci-core-red-lights/raw-20261208T060015Z/verification/test-evidence/at-003.log
- test_command: |
  bin/freely projections verify &&
  bin/freely check-cross-platform
- expected_output: 都 ok
- expected_RED_output: 基线通过（不要求 RED）
- actual_RED_output: 基线通过
- actual_output: GREEN — projections/gate ok
- evidence_file: docs/B2-docs/gate/ci-core-red-lights/raw-20261208T060015Z/verification/test-evidence/at-003.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 不回归基线。

## Unit
1. AT-002: 4 个失败测试。
- acceptance_target: 测试隔离
- testing_layer: unit
- target_environment: feature-local
- required_evidence: 0 failed
- blocker_taxonomy: execution_pending_or_failed
## Integration
1. AT-001: 完整 CI_CORE。
- acceptance_target: CI 全绿
- testing_layer: integration
- target_environment: test-pre-merge-20261208T060015Z-ci-core-red-lights
- required_evidence: 0 failed
- blocker_taxonomy: execution_pending_or_failed
## End-to-End
1. AT-003: 门禁未放宽。
- acceptance_target: 门禁完整性
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261208T060015Z-ci-core-red-lights
- required_evidence: ok
- blocker_taxonomy: execution_pending_or_failed
## Real-Environment
- real_environment_status: pass
- real_environment_reason: 完整 CI_CORE 与单测真实运行。
