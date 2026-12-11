# Pre-Tests: Gitee search 403 state-less fallback
- issue_id: I-20261211T141947Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: search_raw_issue 用单次 state-less 读，不分开 open/closed
- testing_layer: unit
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-001
- case_design: stub _run，断言只有 1 次 search 调用且 --state 为空
- target_environment: fix/raw-20261211T141947Z-merge-receipt-ff
- required_evidence: 契约测试全过
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/gitee-search-fallback/raw-20261211T141947Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-platform-adapter-gitee-search.py
- expected_output: `OK`
- actual_output: 3 ok/0 failed
- evidence_file: docs/B2-docs/platform/gitee-search-fallback/raw-20261211T141947Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: passed
- red_how: fix — 旧实现 open+closed 双读，断言失败

### acceptance-2
- id: AT-002
- requirement: 403 回退用 state-less list + identity title 精准匹配（body 不算 replica）
- testing_layer: integration
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-002
- case_design: test-gitee-search-403-list-fallback.py + test-gitee-search-state-all-fix.py
- target_environment: fix/raw-20261211T141947Z-merge-receipt-ff
- required_evidence: 4 ok + 5 ok
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/gitee-search-fallback/raw-20261211T141947Z/verification/test-evidence/at-002.log
- test_command: `python3 docs/system/workspace/scripts/tests/test-gitee-search-403-list-fallback.py && python3 docs/system/workspace/scripts/tests/test-gitee-search-state-all-fix.py`
- expected_output: 两组 OK
- actual_output: 4 ok + 5 ok
- evidence_file: docs/B2-docs/platform/gitee-search-fallback/raw-20261211T141947Z/verification/test-evidence/at-002.log
- red-green-status: green
- status: passed
- red_how: fix

### acceptance-3
- id: AT-003
- requirement: 真实 token 下 discover 正确解析 raw key（不误匹配 body）
- testing_layer: end-to-end
- surface_kind: end-to-end
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-003
- case_design: 实测 _discover_one 对 141535Z/142443Z 解析出正确 issue id
- target_environment: fix/raw-20261211T141947Z-merge-receipt-ff
- required_evidence: 141535Z→IL28KH，142443Z→IL28NB
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/gitee-search-fallback/raw-20261211T141947Z/verification/test-evidence/at-003.log
- test_command: 独立 python 调 _discover_one（已实测）
- expected_output: 正确 issue id
- actual_output: 141535Z→IL28KH / 142443Z→IL28NB
- evidence_file: docs/B2-docs/platform/gitee-search-fallback/raw-20261211T141947Z/verification/test-evidence/at-003.log
- red-green-status: green
- status: passed
- red_how: fix — 旧实现 body 误匹配返回 IL28U7/IL28U1

## Unit
- acceptance_target: state-less 单次读契约
- testing_layer: unit
- target_environment: fix/raw-20261211T141947Z-merge-receipt-ff
- required_evidence: 3 ok
- blocker_taxonomy: execution_pending_or_failed
1. test-platform-adapter-gitee-search.py — 单次 state-less search

## Integration
- acceptance_target: 403 回退 + identity 匹配 + fail-closed
- testing_layer: integration
- target_environment: fix/raw-20261211T141947Z-merge-receipt-ff
- required_evidence: 4 ok + 5 ok
- blocker_taxonomy: execution_pending_or_failed
1. test-gitee-search-403-list-fallback.py
2. test-gitee-search-state-all-fix.py

## End-to-End
- acceptance_target: 真实 token discover 正确解析
- testing_layer: end-to-end
- target_environment: fix/raw-20261211T141947Z-merge-receipt-ff
- required_evidence: 正确 issue id
- blocker_taxonomy: execution_pending_or_failed
1. raw-issue-pull 物化 raw doc（19s）+ discover 实测

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 真实仓库级 token 下 state-less list 读全量 4s、discover 正确解析，非模拟
