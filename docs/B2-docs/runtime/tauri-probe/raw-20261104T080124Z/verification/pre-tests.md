# Pre-Tests: Probe 定位与桥接契约
- issue_id: I-20261104T080124Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: PROJECT_INTENT 明确 Probe 定位与 Rust 范围
- acceptance_target: AC-1
- testing_layer: unit
- target_environment: test-pre-merge-20261104T080124Z-tauri-probe-positioning
- required_evidence: unittest OK
- evidence_level: integration
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: S1
- case_design: 断言意图文档含专节与诊断/观测定位
- artifact_ref: docs/B2-docs/runtime/tauri-probe/raw-20261104T080124Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-probe-bridge.py -v
- expected_output: OK
- expected_RED_output: AssertionError
- actual_RED_output: RED confirmed
- actual_output: GREEN — 3 tests OK
- evidence_file: docs/B2-docs/runtime/tauri-probe/raw-20261104T080124Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 旧意图文档无该节，断言必失败。

### acceptance-2
- id: AT-002
- requirement: 单一 schema 且三源对齐
- acceptance_target: AC-2/3
- testing_layer: integration
- target_environment: test-pre-merge-20261104T080124Z-tauri-probe-positioning
- required_evidence: unittest OK + CLI
- evidence_level: integration
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S1
- case_design: checker 对三源返回 ok=true
- artifact_ref: docs/B2-docs/runtime/tauri-probe/raw-20261104T080124Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-probe-bridge.py -v
- expected_output: OK
- expected_RED_output: FileNotFoundError
- actual_RED_output: RED confirmed
- actual_output: GREEN — 3 tests OK
- evidence_file: docs/B2-docs/runtime/tauri-probe/raw-20261104T080124Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 旧仓库无 canonical schema，断言必失败。

## Unit
1. AT-001/002: 定位与契约契约。
- acceptance_target: 文档与 schema
- testing_layer: unit
- target_environment: feature-local
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Integration
1. AT-002: 三源一致性。
- acceptance_target: 桥接契约
- testing_layer: integration
- target_environment: test-pre-merge-20261104T080124Z-tauri-probe-positioning
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## End-to-End
1. AT-002: freely check-probe-bridge。
- acceptance_target: 漂移检测
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261104T080124Z-tauri-probe-positioning
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Real-Environment
- real_environment_status: pass
- real_environment_reason: 真实扫描三份桥接文件。
