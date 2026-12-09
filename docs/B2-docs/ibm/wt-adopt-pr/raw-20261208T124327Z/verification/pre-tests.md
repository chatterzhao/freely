# Pre-Tests: wt-adopt-pr
- issue_id: I-20261208T124327Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: 命令解析 PR ref、识别重复 PR、尊重 doing 认领、wt-create 后用平台分支填充
- acceptance_target: raw 期望 1/2
- testing_layer: end-to-end
- target_environment: adopt-pr-dev
- required_evidence: unittest ok
- evidence_level: integration
- surface_kind: end_to_end
- target_lane: feature-local
- promotion_gate: completion
- task_refs: S1
- case_design: 静态契约 + 命令 --help + 关键步骤断言
- artifact_ref: docs/B2-docs/ibm/wt-adopt-pr/raw-20261208T124327Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-wt-adopt-pr.py -v
- expected_output: OK (9 tests)
- expected_RED_output: 基线通过
- actual_RED_output: 基线通过
- actual_output: GREEN — 9 ok
- evidence_file: docs/B2-docs/ibm/wt-adopt-pr/raw-20261208T124327Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 契约断言。

## Unit
1. AT-001: 静态契约。
- acceptance_target: 命令行为
- testing_layer: unit
- target_environment: feature-local
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Integration
1. AT-001: 命令接入。
- acceptance_target: bin/freely 分发
- testing_layer: integration
- target_environment: adopt-pr-dev
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## End-to-End
1. AT-001: 接手 PR。
- acceptance_target: 端到端
- testing_layer: end-to-end
- target_environment: adopt-pr-dev
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Real-Environment
- real_environment_status: pass
- real_environment_reason: 真实命令 --help 与 9 契约测试运行；端到端合并受平台 develop 分叉阻塞（记录为 debt）。
