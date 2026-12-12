# Pre-Tests: I-20261210T083034Z-A
- issue_id: I-20261210T083034Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: init 下一步框不再要求确认已自动填入的 FREELY_REPO_PLATFORMS，并指向 config.toml.example；净减行数
- acceptance_target: raw 期望：下一步提示按 init 实际结果生成
- testing_layer: integration
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-001
- blocker: none
- case_design: 静态解析 freely 的「下一步」box，断言不含「至少需确认: FREELY_REPO_PLATFORMS」且含 config.toml.example；git diff 断言本次改动净减行
- target_environment: fix/raw-20261210T083034Z-init-platform-hint
- required_evidence: 三行 OK
- evidence_level: integration
- artifact_ref: docs/B2-docs/cli/init-next-steps/raw-20261210T083034Z/verification/test-evidence/acceptance-1.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-init-next-steps-platform-hint.py
- expected_output: SUMMARY: 3 ok, 0 failed
- expected_RED_output: FAIL does not ask to confirm FREELY_REPO_PLATFORMS
- actual_RED_output: FAIL does not ask to confirm FREELY_REPO_PLATFORMS
- evidence_file: docs/B2-docs/cli/init-next-steps/raw-20261210T083034Z/verification/test-evidence/acceptance-1.log
- actual_output: SUMMARY: 3 ok, 0 failed
- red-green-status: green
- status: passed
- red_how: fix — 下一步框第 1 步由 3 行压为 2 行，移除已完成的确认提示并指向模板。

## Unit
- acceptance_target: 下一步框结构断言
- testing_layer: unit
- target_environment: fix/raw-20261210T083034Z-init-platform-hint
- required_evidence: AT-001 三行 OK
- blocker_taxonomy: execution_pending_or_failed
1. python3 docs/system/workspace/scripts/tests/unit/test-init-next-steps-platform-hint.py 三行 OK。

## Integration
- acceptance_target: init 实测输出
- testing_layer: integration
- target_environment: test-pre-merge-20261210T083034Z-init-platform-hint
- required_evidence: test 工位重跑 AT-001 green
- blocker_taxonomy: execution_pending_or_failed
1. test 工位重跑 AT-001 green。

## End-to-End
- acceptance_target: 沿 fix → develop 晋级
- testing_layer: end_to_end
- target_environment: develop
- required_evidence: pr-merge-guarded 成功
- blocker_taxonomy: execution_pending_or_failed
1. pr-create → pr-review → pr-merge 后 develop 含新提示。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 纯 CLI 文案/结构断言，不依赖平台 token；行数门禁为预存红（并发 develop 增长），本改动净减 1 行。
