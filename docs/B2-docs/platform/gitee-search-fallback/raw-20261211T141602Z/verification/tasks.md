# Tasks — I-20261211T141602Z-A

- T-001: 实现 GiteeHandler.search_issues 的 403 检测 + _search_issues_via_list 回退
- T-002: 新增 test-gitee-search-403-list-fallback.py（RED/GREEN + 性能契约 + fail-closed 断言）
- T-003: 跑既有 gitee search 回归（性能契约、已知 id）
- T-004: 真实 token 下 raw-issue-pull 端到端物化验证

## 状态

- T-001: done（platform-adapter.py，仅改 GiteeHandler）
- T-002: done（4 ok/0 failed）
- T-003: done（3 ok + 3 ok）
- T-004: done（rc=3 部分成功，双副本物化）
