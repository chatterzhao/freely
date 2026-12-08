# Tasks: I-20261208T105122Z-A

- issue_id: I-20261208T105122Z-A
- owner_issue: docs/B2-docs/platform/raw-replica-reconciliation/raw-20261208T105122Z/issues/I-20261208T105122Z-A.md

- [ ] A1 RED：新增 Gitee state 映射测试，确认当前实现 state=all 导致断言失败
- [ ] A2 RED：新增 GitHub ANSI env 测试，确认当前实现解析失败
- [ ] A3 dev：GiteeHandler.search_issues 归一化 state="all" → ""
- [ ] A4 dev：GitHub handler 机器可读 gh env + 不吞 JSON 解析异常
- [ ] A5 GREEN：运行两个 unittest 全绿
- [ ] A6 test：在 test-pre-merge 工位同步 dev 提交，运行 AT-003 discover-raw 双平台 ok
- [ ] A7 PR：pr-create-guarded → pr-review-guarded → pr-merge-guarded → wt-close
