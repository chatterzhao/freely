# Tasks: I-20261208T105104Z-A

- [ ] S1: 改 `GiteeHandler.search_raw_issue` 为 open+closed 两次搜索合并，读失败返回 None
- [ ] S2: 更新 `test-gitee-issue-search.py` 与 `test-platform-adapter-gitee-search.py` 断言，补 closed 副本合并与读失败用例
- [ ] S3: RED 验证 → GREEN 验证 → 真实 API 搜索回归
- [ ] S4: pr-create → pr-review → pr-merge → wt-close 收口
