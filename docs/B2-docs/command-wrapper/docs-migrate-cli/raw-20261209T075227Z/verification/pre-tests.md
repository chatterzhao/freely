# Pre-Tests: docs-migrate.py CLI 入口补齐
- issue_id: I-20261209T075227Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: bin/docs 存在且可执行，转发到 docs-migrate.py
- acceptance_target: bin/docs 文件可执行；`bash bin/docs --help` 输出含 `migrate,scan`
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: 测试脚本 --only at001 输出 SUMMARY: 3 ok, 0 failed
- artifact_ref: docs/B2-docs/command-wrapper/docs-migrate-cli/raw-20261209T075227Z/verification/test-evidence/green.log
- evidence_level: mock
- test_command: python3 docs/system/workspace/scripts/tests/test-docs-migrate-cli-entry.py --only at001
- expected_output: SUMMARY: 3 ok, 0 failed
- expected_RED_output: bin/docs 不存在，FileNotFoundError
- actual_RED_output: [FAIL] AT001 bin/docs missing — FileNotFoundError（red.log）
- actual_output: SUMMARY: 3 ok, 0 failed（green.log）
- evidence_file: docs/B2-docs/command-wrapper/docs-migrate-cli/raw-20261209T075227Z/verification/test-evidence/green.log
- red-green-status: green
- status: passed
- blocker: execution_pending_or_failed
- red_how: 断言 bin/docs 存在且 --help 可用；未实现 RED

### acceptance-2
- id: AT-002
- requirement: freely docs 派发可用
- acceptance_target: `bash bin/freely docs --help` 与 `bash bin/freely docs migrate --help` 输出 migrate 子命令帮助
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: --only at002 输出 SUMMARY: 3 ok, 0 failed
- artifact_ref: docs/B2-docs/command-wrapper/docs-migrate-cli/raw-20261209T075227Z/verification/test-evidence/green.log
- evidence_level: mock
- test_command: python3 docs/system/workspace/scripts/tests/test-docs-migrate-cli-entry.py --only at002
- expected_output: SUMMARY: 3 ok, 0 failed
- expected_RED_output: freely docs 未知命令
- actual_RED_output: [FAIL] AT002 freely docs unknown command（red.log）
- actual_output: SUMMARY: 3 ok, 0 failed（green.log）
- evidence_file: docs/B2-docs/command-wrapper/docs-migrate-cli/raw-20261209T075227Z/verification/test-evidence/green.log
- red-green-status: green
- status: passed
- blocker: execution_pending_or_failed
- red_how: 断言派发存在；未实现 RED

### acceptance-3
- id: AT-003
- requirement: 既有实现单测不回归
- acceptance_target: python3 -m pytest tests/unit/test-docs-migrate.py -q 全绿（4 passed）
- testing_layer: integration
- target_environment: feature worktree
- required_evidence: --only at003 输出 SUMMARY: 1 ok, 0 failed
- artifact_ref: docs/B2-docs/command-wrapper/docs-migrate-cli/raw-20261209T075227Z/verification/test-evidence/green.log
- evidence_level: mock
- test_command: python3 docs/system/workspace/scripts/tests/test-docs-migrate-cli-entry.py --only at003
- expected_output: SUMMARY: 1 ok, 0 failed
- expected_RED_output: 单测脚本缺失
- actual_RED_output: [FAIL] AT003 legacy unit test missing（red.log）
- actual_output: SUMMARY: 1 ok, 0 failed（green.log）
- evidence_file: docs/B2-docs/command-wrapper/docs-migrate-cli/raw-20261209T075227Z/verification/test-evidence/green.log
- red-green-status: green
- status: passed
- blocker: execution_pending_or_failed
- red_how: 断言既有单测存在并通过

## Unit
- acceptance_target: CLI 入口可达性
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: AT-001..003 全绿
- blocker_taxonomy: execution_pending_or_failed
1. AT001 bin/docs
2. AT002 freely docs
3. AT003 既有单测

## Integration
- acceptance_target: docs-migrate.py 实现未被改动
- testing_layer: integration
- target_environment: feature worktree
- required_evidence: git diff 仅含 bin/docs + runtime/freely 派发 + 治理文档
- blocker_taxonomy: execution_pending_or_failed
1. 无第二套 bash 迁移实现

## End-to-End
- acceptance_target: test-pre-merge 工位 merge 后重跑 3 条 AT 全绿
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261209T075227Z-docs-migrate-cli-entry
- required_evidence: pre 工位 3 条 AT 全绿
- blocker_taxonomy: execution_pending_or_failed
1. merge dev → 重跑

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 仅新增 CLI 薄转发，用真实 bash 调用覆盖，无需实机迁移数据。
