# Pre-Tests: 忽略 issue-index 生成的 docs/B1-docs/ISSUES.md 缓存
- issue_id: I-20261201T072440Z-A

## Acceptance Items

### acceptance-AT-001
- id: AT-001
- requirement: `docs/B1-docs/ISSUES.md` 被 .gitignore 忽略
- acceptance_target: `git check-ignore docs/B1-docs/ISSUES.md` 命中
- testing_layer: unit
- target_environment: test-pre-merge-20261201T072440Z-ignore-generated-issues-md
- required_evidence: 命令退出码 0 且输出该路径
- evidence_level: integration
- artifact_ref: docs/B2-docs/gate/generated-cache-ignore/raw-20261201T072440Z/verification/test-evidence/at-001.log
- test_command: bash docs/system/workspace/scripts/tests/test-generated-cache-ignored.sh at-001
- expected_output: PASS at-001: docs/B1-docs/ISSUES.md is ignored
- expected_RED_output: FAIL at-001: docs/B1-docs/ISSUES.md is NOT ignored
- actual_RED_output: FAIL at-001: docs/B1-docs/ISSUES.md is NOT ignored
- actual_output: PASS at-001: docs/B1-docs/ISSUES.md is ignored
- evidence_file: docs/B2-docs/gate/generated-cache-ignore/raw-20261201T072440Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: passed
- blocker: 
- not_applicable_reason: 
- not_applicable_explanation: 
- replacement_evidence: 
- red_how: 现有仓库未忽略 ISSUES.md，`git check-ignore` 返回非零，脚本打印 FAIL（复现 raw issue 的误判前提）

### acceptance-AT-002
- id: AT-002
- requirement: 生成缓存后 clean 检查不把 ISSUES.md 当成未跟踪工作
- acceptance_target: 生成 docs/B1-docs/ISSUES.md 后 `git ls-files --others --exclude-standard` 不含它
- testing_layer: integration
- target_environment: test-pre-merge-20261201T072440Z-ignore-generated-issues-md
- required_evidence: 过滤结果为空，退出非零表示未检出
- evidence_level: integration
- artifact_ref: docs/B2-docs/gate/generated-cache-ignore/raw-20261201T072440Z/verification/test-evidence/at-002.log
- test_command: bash docs/system/workspace/scripts/tests/test-generated-cache-ignored.sh at-002
- expected_output: PASS at-002: generated cache excluded from untracked scan
- expected_RED_output: FAIL at-002: generated cache appears in untracked scan
- actual_RED_output: FAIL at-002: generated cache appears in untracked scan
- actual_output: PASS at-002: generated cache excluded from untracked scan
- evidence_file: docs/B2-docs/gate/generated-cache-ignore/raw-20261201T072440Z/verification/test-evidence/at-002.log
- red-green-status: green
- status: passed
- blocker: 
- not_applicable_reason: 
- not_applicable_explanation: 
- replacement_evidence: 
- red_how: 未忽略时 touch ISSUES.md 会被 `--exclude-standard` 列出，与 pr-merge-guarded 误判同一逻辑

### acceptance-AT-003
- id: AT-003
- requirement: 真实未跟踪的工作文件仍被 clean 检查判定为阻断
- acceptance_target: 未忽略探针文件出现在 `git ls-files --others --exclude-standard`
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261201T072440Z-ignore-generated-issues-md → develop merge chain
- required_evidence: 探针文件被检出（证明门禁未放宽）
- evidence_level: real_env
- artifact_ref: docs/B2-docs/gate/generated-cache-ignore/raw-20261201T072440Z/verification/test-evidence/at-003.log
- test_command: bash docs/system/workspace/scripts/tests/test-generated-cache-ignored.sh at-003
- expected_output: PASS at-003: real untracked file still detected
- expected_RED_output: (safety guard — 修复前后都应 PASS)
- actual_RED_output: PASS at-003: real untracked file still detected
- actual_output: PASS at-003: real untracked file still detected
- evidence_file: docs/B2-docs/gate/generated-cache-ignore/raw-20261201T072440Z/verification/test-evidence/at-003.log
- red-green-status: green
- status: passed
- blocker: 
- not_applicable_reason: 
- not_applicable_explanation: 
- replacement_evidence: 
- red_how: 安全断言：修复前也必须通过，用于防止「把所有 untracked 都忽略」的过度修复

## Unit
- acceptance_target: .gitignore 对 ISSUES.md 的忽略规则
- testing_layer: unit
- target_environment: test-pre-merge-20261201T072440Z-ignore-generated-issues-md
- required_evidence: git check-ignore 命中
- blocker_taxonomy: execution_pending_or_failed

1. 运行 `bash docs/system/workspace/scripts/tests/test-generated-cache-ignored.sh at-001`，断言 `.gitignore` 命中 `docs/B1-docs/ISSUES.md`（AT-001，证据 at-001.log）。
## Integration
- acceptance_target: clean 检查（--exclude-standard）对生成缓存与真实未跟踪的区分
- testing_layer: integration
- target_environment: test-pre-merge-20261201T072440Z-ignore-generated-issues-md
- required_evidence: AT-002/AT-003 通过
- blocker_taxonomy: execution_pending_or_failed

1. 运行 `bash docs/system/workspace/scripts/tests/test-generated-cache-ignored.sh at-002`，断言生成缓存不出现在 `git ls-files --others --exclude-standard`（AT-002，证据 at-002.log）。
## End-to-End
- acceptance_target: pr-merge-guarded 收尾 clean 检查不再因生成缓存阻断（真实未提交仍阻断）
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261201T072440Z-ignore-generated-issues-md → develop merge chain
- required_evidence: guarded merge receipts + AT-001~003 全绿
- blocker_taxonomy: execution_pending_or_failed

1. 运行 `bash docs/system/workspace/scripts/tests/test-generated-cache-ignored.sh at-003`，断言真实未跟踪探针仍被检出，并在 test-pre-merge 工位跑全脚本三断言全绿（AT-003，证据 at-003.log）。
## Real-Environment
- real_environment_status: pass
- real_environment_reason: 在真实 worktree 上用 git 真实执行 check-ignore / ls-files，不使用 mock
