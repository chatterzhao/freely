# Pre-Tests: issue-sync 裸 raw key 统一解析
- issue_id: I-20261208T045902Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: `_issue_file_for` 对裸 key 与 `raw-<key>` 两种入参均解析到 docs/B1-docs/raw-<key>/issue.md
- acceptance_target: raw AC-1
- testing_layer: unit
- target_environment: test-pre-merge-20261208T045902Z-promote-finalize-id-resolve
- required_evidence: 单元测试通过
- evidence_level: integration
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: T2
- case_design: 沙箱 ISSUES_DIR 含 raw-<key>/issue.md，断言 bare 与 raw- 均返回该文件
- artifact_ref: docs/B2-docs/platform/issue-sync-modules/raw-20261208T045902Z/verification/test-evidence/at-001.log
- test_command: bash docs/system/workspace/scripts/tests/unit/t-issue-sync-id-resolve-01.sh
- expected_output: SUMMARY: all checks passed
- expected_RED_output: FAIL — bare key does not resolve to raw-<key>/issue.md
- actual_RED_output: "FAIL bare key resolves raw-<key>/issue.md (got []); FAIL cmd-promote-finalize must use _issue_file_for; 2 inline concat FAIL"
- actual_output: "SUMMARY: all checks passed (9 ok, 0 failed)"
- evidence_file: docs/B2-docs/platform/issue-sync-modules/raw-20261208T045902Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 修前 `_issue_file_for` 无 raw- 回退且 promote-finalize 内联拼路径，断言失败（见 at-001.log RED 记录）。

### acceptance-2
- id: AT-002
- requirement: cmd-promote 与 cmd-promote-finalize 复用 `_issue_file_for`；B2 I-* 解析不回归
- acceptance_target: raw AC-2/AC-3
- testing_layer: integration
- target_environment: test-pre-merge-20261208T045902Z-promote-finalize-id-resolve
- required_evidence: 单元测试静态断言 + B2 id 解析通过
- evidence_level: integration
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: T3
- case_design: 断言 cmd 文件使用 `_issue_file_for` 且无内联 `$ISSUES_DIR/$raw_id/issue.md`；沙箱 B2 issues/<I-id>.md 可解析
- artifact_ref: docs/B2-docs/platform/issue-sync-modules/raw-20261208T045902Z/verification/test-evidence/at-002.log
- test_command: bash docs/system/workspace/scripts/tests/unit/t-issue-sync-id-resolve-01.sh
- expected_output: SUMMARY: all checks passed
- expected_RED_output: FAIL — promote cmd still inlines $ISSUES_DIR/$raw_id / promote-finalize not using resolver
- actual_RED_output: "FAIL cmd-promote still inlines; FAIL cmd-promote-finalize not using resolver + inlines"
- actual_output: "SUMMARY: all checks passed (9 ok, 0 failed)"
- evidence_file: docs/B2-docs/platform/issue-sync-modules/raw-20261208T045902Z/verification/test-evidence/at-002.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 修前两 cmd 内联拼接，静态断言失败。

### acceptance-3
- id: AT-003
- requirement: 端到端回归：解析单元测试 + issue-sync 受保护分支守卫测试均通过
- acceptance_target: raw AC-4 (端到端)
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261208T045902Z-promote-finalize-id-resolve
- required_evidence: 两测试均退出 0
- evidence_level: integration
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: T4
- case_design: 串联运行新单元测试与既有离线 issue-sync 守卫测试，确认无回归
- artifact_ref: docs/B2-docs/platform/issue-sync-modules/raw-20261208T045902Z/verification/test-evidence/at-003.log
- test_command: bash docs/system/workspace/scripts/tests/unit/t-issue-sync-id-resolve-01.sh && bash bin/test-issue-sync-protected-branch-guard
- expected_output: SUMMARY: all checks passed
- expected_RED_output: 基线：解析单元测试失败
- actual_RED_output: 单元测试 4 项失败（见 at-003.log RED 段）
- actual_output: "单元测试 9 ok 0 failed；test-issue-sync-protected-branch-guard PASS"
- evidence_file: docs/B2-docs/platform/issue-sync-modules/raw-20261208T045902Z/verification/test-evidence/at-003.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 解析测试 RED，串联即失败。

## Unit
1. AT-001: 解析器 bare/raw 双入参。
- acceptance_target: `_issue_file_for` 回退
- testing_layer: unit
- target_environment: feature-local
- required_evidence: SUMMARY all checks passed
- blocker_taxonomy: execution_pending_or_failed

## Integration
1. AT-002: promote 家族复用解析器 + B2 不回归。
- acceptance_target: 命令族解析一致性
- testing_layer: integration
- target_environment: test-pre-merge-20261208T045902Z-promote-finalize-id-resolve
- required_evidence: SUMMARY all checks passed
- blocker_taxonomy: execution_pending_or_failed

## End-to-End
1. AT-003: 单元 + 既有守卫串联回归。
- acceptance_target: 无回归
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261208T045902Z-promote-finalize-id-resolve
- required_evidence: SUMMARY all checks passed
- blocker_taxonomy: execution_pending_or_failed

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 纯本地静态/沙箱断言，不需真实网络或平台写。
