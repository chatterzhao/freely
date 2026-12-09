# Pre-Tests: gitee search state=all 修复
- issue_id: I-20261208T105104Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: GiteeHandler.search_raw_issue 不再传 state=all，改为 open + closed 两次搜索
- acceptance_target: raw 期望 1
- testing_layer: unit
- target_environment: test-pre-merge-20261208T105104Z-gitee-search-state-all
- required_evidence: unittest OK，断言调用序列为 open/closed 且无 all
- evidence_level: integration
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: S1
- case_design: 静态/契约断言 search_raw_issue 的两次 _run 调用 --state 值分别为 open、closed
- artifact_ref: docs/B2-docs/platform/gitee-search-known-id/raw-20261208T105104Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-gitee-issue-search.py -v
- expected_output: OK
- expected_RED_output: AssertionError (state all 仍存在)
- actual_RED_output: RED confirmed — 3 failures: AT001 1 read state=all (expected 2 open/closed); AT002 returned {'matches': []} instead of None; AT003 closed identity issue merged=[] (expected IL2).
- actual_output: GREEN — 5/5 + 17/17 + 2/2 tests OK; real gitee search open returned IL1DX3.
- evidence_file: docs/B2-docs/platform/gitee-search-known-id/raw-20261208T105104Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 运行 test-gitee-search-state-all-fix.py -v，AT001 FAIL（1 read, state=all），bug 可复现。

### acceptance-2
- id: AT-002
- requirement: 任一读取失败返回 None（unknown），不伪造 absence
- acceptance_target: raw 期望 2
- testing_layer: unit
- target_environment: test-pre-merge-20261208T105104Z-gitee-search-state-all
- required_evidence: unittest OK
- evidence_level: integration
- surface_kind: unit
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S1
- case_design: 第二次 search 返回失败时整体 None；两次成功无命中时 {"matches": []}
- artifact_ref: docs/B2-docs/platform/gitee-search-known-id/raw-20261208T105104Z/verification/test-evidence/at-002.log
- test_command: python3 docs/system/workspace/scripts/tests/test-gitee-issue-search.py -v
- expected_output: OK
- expected_RED_output: AssertionError (读失败被当作空命中)
- actual_RED_output: RED confirmed — 3 failures: AT001 1 read state=all (expected 2 open/closed); AT002 returned {'matches': []} instead of None; AT003 closed identity issue merged=[] (expected IL2).
- actual_output: GREEN — 5/5 + 17/17 + 2/2 tests OK; real gitee search open returned IL1DX3.
- evidence_file: docs/B2-docs/platform/gitee-search-known-id/raw-20261208T105104Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 运行 test-gitee-search-state-all-fix.py -v，AT002 FAIL（读失败返回 {'matches': []}），unknown 语义被破坏。

### acceptance-3
- id: AT-003
- requirement: open+closed 合并覆盖历史 closed 副本并按身份过滤
- acceptance_target: raw 期望 3
- testing_layer: integration
- target_environment: test-pre-merge-20261208T105104Z-gitee-search-state-all
- required_evidence: unittest OK + 真实 API 搜索命中
- evidence_level: integration
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S2
- case_design: closed 搜索返回 identity-title issue 能合并进 matches；真实 gitee open 搜索命中 IL1DX3/IL1ECA
- artifact_ref: docs/B2-docs/platform/gitee-search-known-id/raw-20261208T105104Z/verification/test-evidence/at-003.log
- test_command: |
  python3 docs/system/workspace/scripts/tests/test-platform-adapter-gitee-search.py -v &&
  python3 docs/system/workspace/scripts/runtime/gitee-issue.py search --q raw-20261208T095516Z --state open --repo zhaoquan/freely
- expected_output: OK + JSON 列表含 IL1DX3
- expected_RED_output: AssertionError 或 HTTP 400 (state all)
- actual_RED_output: RED confirmed — 3 failures: AT001 1 read state=all (expected 2 open/closed); AT002 returned {'matches': []} instead of None; AT003 closed identity issue merged=[] (expected IL2).
- actual_output: GREEN — 5/5 + 17/17 + 2/2 tests OK; real gitee search open returned IL1DX3.
- evidence_file: docs/B2-docs/platform/gitee-search-known-id/raw-20261208T105104Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 运行 test-gitee-search-state-all-fix.py -v，AT003 FAIL（closed identity issue 未合并），覆盖历史副本能力缺失。

## Unit
1. AT-001/002: 契约断言 open/closed 调用与 unknown 语义。
- acceptance_target: adapter 行为
- testing_layer: unit
- target_environment: feature-local
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Integration
1. AT-002/003: 双请求合并与读失败语义。
- acceptance_target: 跨平台读取
- testing_layer: integration
- target_environment: test-pre-merge-20261208T105104Z-gitee-search-state-all
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## End-to-End
1. AT-003: 真实 gitee API 搜索命中 + wt-create 可物化。
- acceptance_target: 平台 raw issue 发现
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261208T105104Z-gitee-search-state-all
- required_evidence: OK + JSON 命中
- blocker_taxonomy: execution_pending_or_failed
## Real-Environment
- real_environment_status: pass
- real_environment_reason: 真实 gitee v5 search open 返回 bare list 命中已知 raw issue。
