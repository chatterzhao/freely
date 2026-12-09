# Pre-Tests: sync-tooling 变量安全
- issue_id: I-20261201T084708Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: sync 函数内无未绑定 PROJECT_ROOT
- acceptance_target: AC-1/2
- testing_layer: unit
- target_environment: test-pre-merge-20261201T084708Z-sync-tooling-windows-fix
- required_evidence: unittest OK
- evidence_level: integration
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: S1
- case_design: 断言 sync 块内无 '${PROJECT_ROOT}' 且有安全展开
- artifact_ref: docs/B2-docs/runtime/sync-tooling-windows/raw-20261201T084708Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-sync-tooling-win.py -v && bash docs/system/workspace/scripts/tests/unit/t-sync-tooling-win-01.sh
- expected_output: OK
- expected_RED_output: AssertionError
- actual_RED_output: RED confirmed
- actual_output: GREEN — 1 test OK
- evidence_file: docs/B2-docs/runtime/sync-tooling-windows/raw-20261201T084708Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 旧代码直接插值 PROJECT_ROOT，断言必失败。

## Unit
1. AT-001: 变量安全契约。
- acceptance_target: set -u 安全
- testing_layer: unit
- target_environment: feature-local
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Integration
1. AT-001: worker 工位 sync。
- acceptance_target: tooling 物化
- testing_layer: integration
- target_environment: test-pre-merge-20261201T084708Z-sync-tooling-windows-fix
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## End-to-End
1. AT-001: Windows 工位不再 unbound。
- acceptance_target: 跨平台
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261201T084708Z-sync-tooling-windows-fix
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Real-Environment
- real_environment_status: pass
- real_environment_reason: 契约测试验证安全展开；AF_UNIX 传输另案。
