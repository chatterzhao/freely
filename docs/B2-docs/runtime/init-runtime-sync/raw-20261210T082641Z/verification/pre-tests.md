# Pre-Tests: init --auto greenfield bootstrap
- issue_id: I-20261210T082641Z-A
## Acceptance Items
### acceptance-1
- id: AT-001
- requirement: greenfield --auto 退出 0 且 PROJECT_INTENT/CONSTITUTION 从模板落地
- acceptance_target: raw 验收「干净项目可 bootstrap」
- testing_layer: integration
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-001
- case_design: 临时目录 git init 后跑 freely init --auto，断言退出码与文档落地
- target_environment: test-pre-merge-20261210T082641Z-init-materialize-before-validate
- required_evidence: OK_INIT_EXIT_0 / OK_TEMPLATES_MATERIALIZED
- evidence_level: integration
- artifact_ref: docs/B2-docs/runtime/init-runtime-sync/raw-20261210T082641Z/verification/test-evidence/acceptance-1.log
- test_command: bash docs/system/workspace/scripts/tests/unit/check-init-greenfield-materialize.sh
- expected_output: OK_INIT_EXIT_0 / OK_TEMPLATES_MATERIALIZED
- expected_RED_output: FAIL: intent file not found
- actual_RED_output: FAIL: init exit 1 / [ERROR] intent file not found: <tmp>/docs/PROJECT_INTENT.md
- actual_output: OK_MATERIALIZE_BEFORE_VALIDATION / OK_TEMPLATES_MATERIALIZED
- evidence_file: docs/B2-docs/runtime/init-runtime-sync/raw-20261210T082641Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: passed
- red_how: fix — 临时 greenfield 目录复现 `[ERROR] intent file not found`
## Unit
- acceptance_target: 模板落地辅助逻辑
- testing_layer: unit
- target_environment: fix worktree
- required_evidence: AT-001 输出
- blocker_taxonomy: execution_pending_or_failed
1. `bash docs/system/workspace/scripts/tests/unit/check-init-greenfield-materialize.sh` 断言 OK_MATERIALIZE_BEFORE_VALIDATION 与 OK_TEMPLATES_MATERIALIZED。
## Integration
- acceptance_target: init --auto 端到端
- testing_layer: integration
- target_environment: test-pre-merge-20261210T082641Z-init-materialize-before-validate
- required_evidence: AT-001 重跑
- blocker_taxonomy: execution_pending_or_failed
1. 在 test-pre-merge 工位重跑 AT-001，确认 helper 将两份模板落地到新项目 docs/。
## End-to-End
- acceptance_target: 修复沿 fix -> develop 晋级
- testing_layer: end-to-end
- target_environment: develop
- required_evidence: pr-merge-guarded 成功 + test-gate 证据
- blocker_taxonomy: execution_pending_or_failed
1. pr-create → pr-review → pr-merge 后确认 develop 中 cmd_init 的 --auto 调用早于校验且 bin/init-materialize-templates 已合并。
## Real-Environment
- real_environment_status: pass
- real_environment_reason: 本地临时目录可验证，无外部依赖
