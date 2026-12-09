# Pre-Tests: sync-tooling PROJECT_ROOT 绑定
- issue_id: I-20261130T153553Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: cmd_sync_tooling 安全导出 PROJECT_ROOT
- acceptance_target: AC-1
- testing_layer: unit
- target_environment: test-pre-merge-20261130T153553Z-sync-tooling-project-root
- required_evidence: contract script OK
- evidence_level: integration
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: S1
- case_design: 静态断言 cmd_sync_tooling 内 PROJECT_ROOT:-project 展开
- artifact_ref: docs/B2-docs/command-wrapper/sync-tooling-project-root/raw-20261130T153553Z/verification/test-evidence/at-001.log
- test_command: bash docs/system/workspace/scripts/tests/test-sync-tooling-project-root.sh
- expected_output: OK
- expected_RED_output: FAIL
- actual_RED_output: RED confirmed
- actual_output: GREEN — OK
- evidence_file: docs/B2-docs/command-wrapper/sync-tooling-project-root/raw-20261130T153553Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 旧入口未导出，断言必失败。

### acceptance-2
- id: AT-002
- requirement: worker assign 安全展开且语法合法
- acceptance_target: AC-2/3
- testing_layer: integration
- target_environment: test-pre-merge-20261130T153553Z-sync-tooling-project-root
- required_evidence: contract script OK + bash -n
- evidence_level: integration
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S1
- case_design: 断言不再直接插值未绑定的 PROJECT_ROOT；bash -n
- artifact_ref: docs/B2-docs/command-wrapper/sync-tooling-project-root/raw-20261130T153553Z/verification/test-evidence/at-001.log
- test_command: bash docs/system/workspace/scripts/tests/test-sync-tooling-project-root.sh
- expected_output: OK
- expected_RED_output: FAIL
- actual_RED_output: RED confirmed
- actual_output: GREEN — OK
- evidence_file: docs/B2-docs/command-wrapper/sync-tooling-project-root/raw-20261130T153553Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 旧插值未绑定，断言必失败。

## Unit
1. AT-001/002: 入口绑定契约。
- acceptance_target: 变量绑定
- testing_layer: unit
- target_environment: feature-local
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Integration
1. AT-002: worker assign 路径。
- acceptance_target: agent-table 分配
- testing_layer: integration
- target_environment: test-pre-merge-20261130T153553Z-sync-tooling-project-root
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## End-to-End
1. AT-001: 非主工位 sync-tooling 不崩溃。
- acceptance_target: bootstrap 物化
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261130T153553Z-sync-tooling-project-root
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Real-Environment
- real_environment_status: pass
- real_environment_reason: 契约脚本 + bash -n。
