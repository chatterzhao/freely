# Pre-Tests: B0 平台 open issue 广搜
- issue_id: I-20261208T063451Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: 意图编译层按平台语义编译关键词
- acceptance_target: AC-1
- testing_layer: unit
- target_environment: test-pre-merge-20261208T063451Z-b0-platform-issue-broad-search
- required_evidence: unittest OK
- evidence_level: integration
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: S1
- case_design: GitHub AND/OR/repo/state 限定符；Gitee 空格 OR 且无字面 +
- artifact_ref: docs/B2-docs/platform/b0-platform-issue-broad-search/raw-20261208T063451Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-b0-platform-issue-search.py -v
- expected_output: OK
- expected_RED_output: AttributeError (function missing)
- actual_RED_output: RED confirmed
- actual_output: GREEN — 6 tests OK
- evidence_file: docs/B2-docs/platform/b0-platform-issue-broad-search/raw-20261208T063451Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 旧 adapter 无该函数，断言必失败。

### acceptance-2
- id: AT-002
- requirement: 跨平台搜索去重且 unknown 不当空结果
- acceptance_target: AC-1
- testing_layer: integration
- target_environment: test-pre-merge-20261208T063451Z-b0-platform-issue-broad-search
- required_evidence: unittest OK
- evidence_level: integration
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S1
- case_design: stub 两平台，一失败返回 unknown，身份相同的 issue 去重
- artifact_ref: docs/B2-docs/platform/b0-platform-issue-broad-search/raw-20261208T063451Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-b0-platform-issue-search.py -v
- expected_output: OK
- expected_RED_output: AttributeError
- actual_RED_output: RED confirmed
- actual_output: GREEN — 6 tests OK
- evidence_file: docs/B2-docs/platform/b0-platform-issue-broad-search/raw-20261208T063451Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 旧 adapter 无该函数，断言必失败。

### acceptance-3
- id: AT-003
- requirement: 真实 dry-run 两平台 ok 且含命中与治理决策
- acceptance_target: AC-3
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261208T063451Z-b0-platform-issue-broad-search
- required_evidence: dry-run JSON
- evidence_level: real_env
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S2
- case_design: search-all B0 gitee 返回 platforms gitee=ok/github=ok 且含 IL1AFO
- artifact_ref: docs/B2-docs/platform/b0-platform-issue-broad-search/raw-20261208T063451Z/verification/test-evidence/dry-run.json
- test_command: python3 docs/system/workspace/scripts/sync/platform-adapter.py search-all B0 gitee
- expected_output: platforms ok + results 含 IL1AFO
- expected_RED_output: unknown subcommand
- actual_RED_output: RED confirmed
- actual_output: GREEN — 17 results, two platforms ok, includes IL1AFO
- evidence_file: docs/B2-docs/platform/b0-platform-issue-broad-search/raw-20261208T063451Z/verification/test-evidence/dry-run.json
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 旧 CLI 无 search-all，real dry-run 不可执行。

## Unit
1. AT-001/002: 契约单测。
- acceptance_target: 意图编译与去重
- testing_layer: unit
- target_environment: feature-local
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Integration
1. AT-002: 跨平台 unknown 语义。
- acceptance_target: 平台读取
- testing_layer: integration
- target_environment: test-pre-merge-20261208T063451Z-b0-platform-issue-broad-search
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## End-to-End
1. AT-003: 真实 dry-run。
- acceptance_target: 平台广搜
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261208T063451Z-b0-platform-issue-broad-search
- required_evidence: JSON
- blocker_taxonomy: execution_pending_or_failed
## Real-Environment
- real_environment_status: pass
- real_environment_reason: 两平台 API 实读成功，17 命中含自身。
