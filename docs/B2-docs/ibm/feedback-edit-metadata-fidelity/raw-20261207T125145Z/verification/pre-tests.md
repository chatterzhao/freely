# Pre-Tests: feedback edit 元数据保真
- issue_id: I-20261207T125145Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: discovery 回读平台 body 解析出完整 metadata 与真实 workflow_kind
- acceptance_target: raw 期望 1
- testing_layer: unit
- target_environment: test-pre-merge-20261207T125145Z-feedback-edit-metadata-fidelity
- required_evidence: unittest ok
- evidence_level: integration
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: S2
- case_design: parse 平台 HTML 注释 body，断言 severity/phase_state/workflow_kind
- artifact_ref: docs/B2-docs/ibm/feedback-edit-metadata-fidelity/raw-20261207T125145Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-feedback-edit-metadata-fidelity.py -v
- expected_output: OK
- expected_RED_output: AttributeError: metadata_from_platform_body not found
- actual_RED_output: RED confirmed
- actual_output: GREEN — 6 ok
- evidence_file: docs/B2-docs/ibm/feedback-edit-metadata-fidelity/raw-20261207T125145Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 当前无解析函数，断言必失败。

### acceptance-2
- id: AT-002
- requirement: edit 推送平台 body 用 platform_body 投影（HTML 注释格式），不回退 YAML
- acceptance_target: raw 期望 2
- testing_layer: integration
- target_environment: test-pre-merge-20261207T125145Z-feedback-edit-metadata-fidelity
- required_evidence: unittest ok
- evidence_level: integration
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S2
- case_design: 断言 build_edit_platform_body 输出 HTML 注释头 + real wk + 新正文；runtime 用统一契约
- artifact_ref: docs/B2-docs/ibm/feedback-edit-metadata-fidelity/raw-20261207T125145Z/verification/test-evidence/at-002.log
- test_command: python3 docs/system/workspace/scripts/tests/test-feedback-edit-metadata-fidelity.py -v
- expected_output: OK
- expected_RED_output: AttributeError / --build-platform-body not found
- actual_RED_output: RED confirmed
- actual_output: GREEN — 6 ok
- evidence_file: docs/B2-docs/ibm/feedback-edit-metadata-fidelity/raw-20261207T125145Z/verification/test-evidence/at-002.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 当前直写 YAML，断言必失败。

### acceptance-3
- id: AT-003
- requirement: 既有 discovery 测试与 RED 测试全绿
- acceptance_target: raw 期望 3
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261207T125145Z-feedback-edit-metadata-fidelity
- required_evidence: 既有测试 OK
- evidence_level: integration
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S3
- case_design: 运行既有 discovery module + platform discovery 测试
- artifact_ref: docs/B2-docs/ibm/feedback-edit-metadata-fidelity/raw-20261207T125145Z/verification/test-evidence/at-003.log
- test_command: |
  python3 docs/system/workspace/scripts/tests/test-feedback-edit-discovery-module.py --case all &&
  python3 docs/system/workspace/scripts/tests/test-feedback-edit-platform-discovery.py
- expected_output: OK
- expected_RED_output: 基线通过（不要求 RED）
- actual_RED_output: 基线通过
- actual_output: OK (既有测试)
- evidence_file: docs/B2-docs/ibm/feedback-edit-metadata-fidelity/raw-20261207T125145Z/verification/test-evidence/at-003.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 不回归基线。

## Unit
1. AT-001: 解析契约。
- acceptance_target: metadata 解析
- testing_layer: unit
- target_environment: feature-local
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Integration
1. AT-002: platform_body 投影 + runtime 接线。
- acceptance_target: 格式保真
- testing_layer: integration
- target_environment: test-pre-merge-20261207T125145Z-feedback-edit-metadata-fidelity
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## End-to-End
1. AT-003: 既有测试回归。
- acceptance_target: 无回归
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261207T125145Z-feedback-edit-metadata-fidelity
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Real-Environment
- real_environment_status: pass
- real_environment_reason: 真实平台 body 已验证可被解析；测试用固定 payload。
