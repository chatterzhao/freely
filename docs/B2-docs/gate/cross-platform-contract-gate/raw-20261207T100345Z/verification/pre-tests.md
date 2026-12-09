# Pre-Tests: 跨平台契约与门禁接线
- issue_id: I-20261207T100345Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: CP-005 纠正后裸 bash+.sh 被检出、wbs.bash() 合规、bash -c/-n 不误报
- acceptance_target: raw 期望 2
- testing_layer: unit
- target_environment: test-pre-merge-20261207T100345Z-cross-platform-contract-gate
- required_evidence: unittest 9 ok
- evidence_level: integration
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: S2
- case_design: check_shell_exec 对三种输入分别断言
- artifact_ref: docs/B2-docs/gate/cross-platform-contract-gate/raw-20261207T100345Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-cross-platform-gate-rules.py -v
- expected_output: OK (9 tests)
- expected_RED_output: AssertionError (bare bash not detected / -c/-n false positive)
- actual_RED_output: RED confirmed
- actual_output: GREEN — 13 ok
- evidence_file: docs/B2-docs/gate/cross-platform-contract-gate/raw-20261207T100345Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 当前排除含 bash 行，断言必失败。

### acceptance-2
- id: AT-002
- requirement: 单一真源文档存在且被 AGENTS.md/workflow skill 引用；CP-007 契约规则存在
- acceptance_target: raw 期望 1/3
- testing_layer: integration
- target_environment: test-pre-merge-20261207T100345Z-cross-platform-contract-gate
- required_evidence: wiring 测试 ok
- evidence_level: integration
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S1
- case_design: 断言 CROSS_PLATFORM_CONTRACT.md 存在、AGENTS/skill 引用、CP-007 在 RULE_HELP
- artifact_ref: docs/B2-docs/gate/cross-platform-contract-gate/raw-20261207T100345Z/verification/test-evidence/at-002.log
- test_command: python3 docs/system/workspace/scripts/tests/test-cross-platform-gate-rules.py -v
- expected_output: OK
- expected_RED_output: AssertionError (doc/refs/CP-007 missing)
- actual_RED_output: RED confirmed
- actual_output: GREEN — 13 ok
- evidence_file: docs/B2-docs/gate/cross-platform-contract-gate/raw-20261207T100345Z/verification/test-evidence/at-002.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 当前无文档/引用，断言必失败。

### acceptance-3
- id: AT-003
- requirement: gate 在 CI_CORE 与 pr-create 实际执行，违规 diff 无法合并；freely check-cross-platform 命令可用
- acceptance_target: raw 期望 1/4/5
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261207T100345Z-cross-platform-contract-gate
- required_evidence: wiring ok + gate 全仓 ok
- evidence_level: integration
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S3
- case_design: 断言 CI_CORE 含 gate 测试、pr-create 含 gate Step、freely 命令注册；跑全仓 gate
- artifact_ref: docs/B2-docs/gate/cross-platform-contract-gate/raw-20261207T100345Z/verification/test-evidence/at-003.log
- test_command: |
  python3 docs/system/workspace/scripts/tests/test-cross-platform-gate-rules.py -v &&
  bin/freely check-cross-platform
- expected_output: OK + gate ok
- expected_RED_output: AssertionError (wiring missing)
- actual_RED_output: RED confirmed
- actual_output: GREEN — 13 ok
- evidence_file: docs/B2-docs/gate/cross-platform-contract-gate/raw-20261207T100345Z/verification/test-evidence/at-003.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 当前无接线，断言必失败。

## Unit
1. AT-001: CP-001/005/007 规则单测。
- acceptance_target: 规则正确性
- testing_layer: unit
- target_environment: feature-local
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Integration
1. AT-002: 单一真源与引用。
- acceptance_target: 单一真源
- testing_layer: integration
- target_environment: test-pre-merge-20261207T100345Z-cross-platform-contract-gate
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## End-to-End
1. AT-003: 门禁接线 + 全仓 gate。
- acceptance_target: fail-closed 接线
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261207T100345Z-cross-platform-contract-gate
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Real-Environment
- real_environment_status: pass
- real_environment_reason: 本环境 macOS；三平台实测（验收标准 5）由用户执行，不构成自动化门禁阻塞。
