# Pre-Tests: pr-merge 平台角色
- issue_id: I-20261211T082251Z-A
## Acceptance Items
### acceptance-1
- id: AT-001
- requirement: pr-merge 的 verdict/PR号/close-pr 按 primary 角色，非硬编码 github
- acceptance_target: raw 验收「gitee-primary 项目正确关主仓 PR」
- testing_layer: integration
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-001
- case_design: 断言源码使用 _PM_PRIMARY_PLATFORM/_PM_PRIMARY_REMOTE 且 github-only 兜底被门控，并验证本仓 primary=gitee
- target_environment: fix/raw-20261211T082251Z-pr-close-platform-roles
- required_evidence: OK_ROLE_AWARE_PR_LIFECYCLE / OK_PRIMARY_PLATFORM_RESOLVED
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/pr-lifecycle-roles/raw-20261211T082251Z/verification/test-evidence/acceptance-1.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-pr-merge-platform-roles.py
- expected_output: OK_ROLE_AWARE_PR_LIFECYCLE / OK_PRIMARY_PLATFORM_RESOLVED
- expected_RED_output: AssertionError: no role-derived primary
- actual_RED_output: AssertionError: no role-derived primary
- actual_output: OK_ROLE_AWARE_PR_LIFECYCLE / OK_PRIMARY_PLATFORM_RESOLVED
- evidence_file: docs/B2-docs/platform/pr-lifecycle-roles/raw-20261211T082251Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: passed
- red_how: fix — 基线硬编码 github；改用角色后断言通过。
## Unit
- acceptance_target: 角色解析断言
- testing_layer: unit
- target_environment: fix/raw-20261211T082251Z-pr-close-platform-roles
- required_evidence: AT-001 输出
- blocker_taxonomy: execution_pending_or_failed
1. `python3 docs/system/workspace/scripts/tests/unit/test-pr-merge-platform-roles.py` 全绿。
## Integration
- acceptance_target: 合并门禁按角色运行
- testing_layer: integration
- target_environment: test-pre-merge-20261211T082251Z-pr-close-platform-roles
- required_evidence: AT-001 在 test-pre-merge 工位重跑
- blocker_taxonomy: execution_pending_or_failed
1. AT-001 dev green；merge 后重跑。
## End-to-End
- acceptance_target: 修复沿 fix → develop 晋级
- testing_layer: end-to-end
- target_environment: develop
- required_evidence: pr-merge-guarded 成功 + test-gate 证据
- blocker_taxonomy: execution_pending_or_failed
1. pr-create → pr-review → pr-merge 后 develop 具备角色感知。
## Real-Environment
- real_environment_status: pass
- real_environment_reason: 源码/配置断言覆盖唯一改动面，无需外部平台写入。
