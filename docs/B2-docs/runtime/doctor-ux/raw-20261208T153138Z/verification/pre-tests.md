# Pre-Tests: doctor UX
- issue_id: I-20261208T153138Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: init/doctor 支持 --help
- acceptance_target: AC-1
- testing_layer: unit
- target_environment: test-pre-merge-20261208T153138Z-doctor-ux-help
- required_evidence: unittest OK
- evidence_level: integration
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: S1
- case_design: 断言两个 cmd 函数含 --help|-h 分支
- artifact_ref: docs/B2-docs/runtime/doctor-ux/raw-20261208T153138Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-doctor-ux.py -v
- expected_output: OK
- expected_RED_output: AssertionError
- actual_RED_output: RED confirmed
- actual_output: GREEN — 2 tests OK
- evidence_file: docs/B2-docs/runtime/doctor-ux/raw-20261208T153138Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 旧代码无 --help 分支，断言必失败。

### acceptance-2
- id: AT-002
- requirement: agent identity 失败给出可执行下一步
- acceptance_target: AC-2/3
- testing_layer: integration
- target_environment: test-pre-merge-20261208T153138Z-doctor-ux-help
- required_evidence: unittest OK
- evidence_level: integration
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S1
- case_design: 断言报错含配置路径与复查命令
- artifact_ref: docs/B2-docs/runtime/doctor-ux/raw-20261208T153138Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-doctor-ux.py -v
- expected_output: OK
- expected_RED_output: AssertionError
- actual_RED_output: RED confirmed
- actual_output: GREEN — 2 tests OK
- evidence_file: docs/B2-docs/runtime/doctor-ux/raw-20261208T153138Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 旧报错无下一步，断言必失败。

## Unit
1. AT-001/002: UX 契约。
- acceptance_target: 帮助与错误指引
- testing_layer: unit
- target_environment: feature-local
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Integration
1. AT-002: fail-closed 可读性。
- acceptance_target: 诊断输出
- testing_layer: integration
- target_environment: test-pre-merge-20261208T153138Z-doctor-ux-help
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## End-to-End
1. AT-001: CLI --help 实测。
- acceptance_target: 子命令可用性
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261208T153138Z-doctor-ux-help
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Real-Environment
- real_environment_status: pass
- real_environment_reason: 真实 CLI --help 输出验证。
