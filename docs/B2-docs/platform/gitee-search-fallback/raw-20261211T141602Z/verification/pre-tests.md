# Pre-Tests: Gitee search 403 fallback

- issue_id: I-20261211T141602Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: search 返回 403 时回退到 list 并按 identity title 过滤命中
- testing_layer: unit
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-001
- case_design: stub GiteeHandler._run，search 返回 rc=1 + stdout 含 "HTTP 403"，list 返回两页（一页含 target + unrelated，一页空）；断言 search_raw_issue 只命中 identity title 的 issue 且调用了 list
- target_environment: fix/raw-20261211T141602Z-search-list-fallback
- required_evidence: test_command rc=0、4 ok/0 failed
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/gitee-search-fallback/raw-20261211T141602Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-gitee-search-403-list-fallback.py
- expected_output: `Ran 4 tests ... OK`
- expected_RED_output: `FAILED (failures=1)` — test_403_falls_back_to_list_and_finds_identity 得到 0 matches
- actual_RED_output: RED 实测 1 failed（403 场景 0 matches）
- actual_output: GREEN 实测 4 ok/0 failed
- evidence_file: docs/B2-docs/platform/gitee-search-fallback/raw-20261211T141602Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: passed
- red_how: fix — 未修时 search 403 直接 return None，无 list 回退

### acceptance-2
- id: AT-002
- requirement: 健康 search 不触发 list，性能契约不破；非 403 失败保持 None
- testing_layer: unit
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-002
- case_design: 同测试文件的 test_non_permission_failure_stays_none 与 test_healthy_search_does_not_use_list
- target_environment: fix/raw-20261211T141602Z-search-list-fallback
- required_evidence: 两断言通过（transport 失败 None；健康 search 全 search 调用）
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/gitee-search-fallback/raw-20261211T141602Z/verification/test-evidence/at-002.log
- test_command: python3 docs/system/workspace/scripts/tests/test-gitee-search-403-list-fallback.py
- expected_output: `Ran 4 tests ... OK`
- actual_output: GREEN 实测通过
- evidence_file: docs/B2-docs/platform/gitee-search-fallback/raw-20261211T141602Z/verification/test-evidence/at-002.log
- red-green-status: green
- status: passed
- red_how: fix

### acceptance-3
- id: AT-003
- requirement: 既有 gitee search 回归（性能契约 + 已知 id）不破
- testing_layer: integration
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-003
- case_design: 跑 test-platform-adapter-gitee-search.py 与 test-gitee-search-known-id.py
- target_environment: fix/raw-20261211T141602Z-search-list-fallback
- required_evidence: 两组测试全过（3 ok + 3 ok）
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/gitee-search-fallback/raw-20261211T141602Z/verification/test-evidence/at-003.log
- test_command: `python3 docs/system/workspace/scripts/tests/test-platform-adapter-gitee-search.py && python3 docs/system/workspace/scripts/tests/test-gitee-search-known-id.py`
- expected_output: 两组 `OK`
- actual_output: GREEN 实测 3 ok + 3 ok
- evidence_file: docs/B2-docs/platform/gitee-search-fallback/raw-20261211T141602Z/verification/test-evidence/at-003.log
- red-green-status: green
- status: passed
- red_how: fix

### acceptance-4
- id: AT-004
- requirement: 真实仓库级 token 下 raw-issue-pull 可物化 raw doc（双平台识别）
- testing_layer: end-to-end
- surface_kind: end-to-end
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-004
- case_design: 在 fix 工位跑 freely raw-issue-pull --raw-key 20261211T141602Z --platform gitee，检查 issue.md frontmatter 含 gitee IL28KK + github 5467
- target_environment: fix/raw-20261211T141602Z-search-list-fallback
- required_evidence: issue.md 生成且 platform_ids 双副本齐全
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/gitee-search-fallback/raw-20261211T141602Z/verification/test-evidence/at-004.log
- test_command: freely raw-issue-pull --raw-key 20261211T141602Z --platform gitee
- expected_output: 物化 issue.md；rc=3（部分成功，assignee 403 记 debt，非阻塞）
- actual_output: 实测 rc=3，issue.md 含 gitee IL28KK + github 5467 双副本
- evidence_file: docs/B2-docs/platform/gitee-search-fallback/raw-20261211T141602Z/verification/test-evidence/at-004.log
- red-green-status: green
- status: passed
- red_how: fix — 未修时 raw-issue-pull 报 replicas unresolved 直接失败

## Unit
- acceptance_target: GiteeHandler.search_issues 403 检测 + _search_issues_via_list 回退的静态与单元断言
- testing_layer: unit
- target_environment: fix/raw-20261211T141602Z-search-list-fallback
- required_evidence: 4 ok/0 failed
- blocker_taxonomy: execution_pending_or_failed
1. test-gitee-search-403-list-fallback.py — 403 回退、过滤、fail-closed、健康 search 四断言

## Integration
- acceptance_target: 既有 gitee search 性能契约与已知 id 回归不破
- testing_layer: integration
- target_environment: fix/raw-20261211T141602Z-search-list-fallback
- required_evidence: 3 ok + 3 ok
- blocker_taxonomy: execution_pending_or_failed
1. test-platform-adapter-gitee-search.py — 健康 token 不触发 list（性能契约）
2. test-gitee-search-known-id.py — 已知 id 路径不退化

## End-to-End
- acceptance_target: 真实仓库级 token 下 raw-issue-pull 可物化、双平台副本识别
- testing_layer: end-to-end
- target_environment: fix/raw-20261211T141602Z-search-list-fallback → gitee/github
- required_evidence: issue.md 含 gitee IL28KK + github 5467 双副本
- blocker_taxonomy: execution_pending_or_failed
1. freely raw-issue-pull --raw-key 20261211T141602Z --platform gitee — rc=3（部分成功，assignee 403 记 debt），双副本物化

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 真实 Gitee 仓库级 token（无 search 权限）下 raw-issue-pull 成功物化，非模拟
