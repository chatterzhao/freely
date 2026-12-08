# Pre-Tests: 平台副本探测归一化（Gitee state + GitHub 机器可读输出）
- issue_id: I-20261208T105122Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: Gitee search_raw_issue 不再发送 state=all，单次服务端读仍能发现 open 与 closed 副本
- acceptance_target: B1 acceptance_criteria #1
- testing_layer: unit
- target_environment: feature-local
- required_evidence: 单元测试 PASS，断言 gitee-issue.py search 调用参数 state 为空且返回 open+closed 匹配
- evidence_level: mock
- artifact_ref: docs/system/workspace/scripts/tests/test-platform-adapter-gitee-search.py
- test_command: python3 docs/system/workspace/scripts/tests/test-platform-adapter-gitee-search.py
- expected_output: Ran 3 tests ... OK（含 test_state_all_is_normalized_to_single_plain_read）
- expected_RED_output: FAIL: test_state_all_is_normalized_to_single_plain_read（当前实现传入 state=all）
- actual_RED_output: FAIL: test_state_all_is_normalized_to_single_plain_read；AssertionError: 'all' != ''；Ran 3 tests, FAILED (failures=1)
- actual_output: Ran 3 tests in 0.001s — OK
- evidence_file: docs/B2-docs/platform/raw-replica-reconciliation/raw-20261208T105122Z/verification/test-evidence/acceptance-1-green.log
- red-green-status: green
- status: passed
- blocker: (失败时填写)
- red_how: 运行上述 unittest；当前实现把 state=all 传给 _run，断言失败 'all' != ''，证明 bug 存在

### acceptance-2
- id: AT-002
- requirement: GitHub search_raw_issue 在 FORCE_COLOR 环境下仍能解析 gh --json
- acceptance_target: B1 acceptance_criteria #2
- testing_layer: unit
- target_environment: feature-local
- required_evidence: 单元测试 PASS，断言 gh 调用 env 含 NO_COLOR=1 且带 ANSI 的 stdout 可被解析为匹配列表
- evidence_level: mock
- artifact_ref: docs/system/workspace/scripts/tests/test-platform-adapter-gh-plain-env.py
- test_command: python3 docs/system/workspace/scripts/tests/test-platform-adapter-gh-plain-env.py
- expected_output: Ran 3 tests ... OK
- expected_RED_output: FAIL（当前实现不传 NO_COLOR，且 json.loads 抛 JSONDecodeError 被吞成 None）
- actual_RED_output: FAILED (failures=2)；test_gh_search_disables_color_env 与 test_gh_rest_fallback_disables_color_env 均 AssertionError: None != '1'
- actual_output: Ran 3 tests in 0.001s — OK（search/fetch/REST 三处 env 断言）
- evidence_file: docs/B2-docs/platform/raw-replica-reconciliation/raw-20261208T105122Z/verification/test-evidence/acceptance-2-green.log
- red-green-status: green
- status: passed
- blocker: (失败时填写)
- red_how: 运行上述 unittest；FakeResult 捕获 gh 调用 kwargs，当前 env 无 NO_COLOR，两个断言失败，证明 bug 存在

### acceptance-3
- id: AT-003
- requirement: 双平台副本探测从平台 OPEN issue 找到 raw-20261208T105122Z，无 search_unreadable/transport_unavailable
- acceptance_target: B1 acceptance_criteria #3/#4
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261208T105122Z-gitee-search-state-all
- required_evidence: discover-raw 输出 gitee/github 均 status=ok，issue_id 分别 IL1ECE / 5034
- evidence_level: integration
- artifact_ref: docs/system/workspace/scripts/sync/platform-adapter.py
- test_command: env -u FORCE_COLOR -u CLICOLOR_FORCE -u CLICOLOR python3 docs/system/workspace/scripts/sync/platform-adapter.py discover-raw 20261208T105122Z
- expected_output: JSON 中 gitee.status=ok（IL1ECE）且 github.status=ok（5034），无 unknown
- expected_RED_output: gitee.status=unknown reason=search_unreadable（HTTP 400）；修 Gitee 后若未修 gh，则 github.status=unknown
- actual_RED_output: gitee=unknown/search_unreadable；github=unknown/search_unreadable（双平台均未发现副本）
- actual_output: gitee.status=ok(IL1ECE); github.status=ok(5034); no unknown
- evidence_file: docs/B2-docs/platform/raw-replica-reconciliation/raw-20261208T105122Z/verification/test-evidence/acceptance-3-green.log
- red-green-status: green
- status: passed
- blocker: (失败时填写)
- red_how: 只读执行 discover-raw；双平台均返回 unknown/search_unreadable，证明 wt-create 前置校验被误判阻断

## Unit
- acceptance_target: Gitee state 映射与 GitHub ANSI 解析的纯函数/受控 subprocess 行为
- testing_layer: unit
- target_environment: feature-local
- required_evidence: AT-001/AT-002 unittest 全绿
- blocker_taxonomy: execution_pending_or_failed
1. 运行 test-platform-adapter-gitee-search.py 与 test-platform-adapter-gh-plain-env.py

## Integration
- acceptance_target: platform-adapter 跨平台副本发现（Gitee + GitHub）
- testing_layer: integration
- target_environment: test-pre-merge-20261208T105122Z-gitee-search-state-all
- required_evidence: AT-003 discover-raw 双平台 ok
- blocker_taxonomy: execution_pending_or_failed
1. 将 dev 提交 merge 到 test-pre-merge 工位
2. 执行 AT-003 并保存输出

## End-to-End
- acceptance_target: 平台来源 raw issue 可被 wt-create 物化，门禁不因副本探测失败而阻断
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261208T105122Z-gitee-search-state-all → develop merge chain
- required_evidence: pr-create/pr-merge guarded receipts；discover-raw ok 后 wt-create 不再报 replicas unavailable
- blocker_taxonomy: execution_pending_or_failed
1. pr-create-guarded → pr-review-guarded → pr-merge-guarded
2. 合并后用另一个平台 OPEN raw key 触发一次只读 discover-raw 确认

## Real-Environment
- real_environment_status: pass
- real_environment_reason: feature 工位实机双平台 discover-raw 双 ok；test-pre-merge 复验待执行
