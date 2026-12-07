# Tasks: I-20261207T055200Z-A

- issue_id: I-20261207T055200Z-A

## S1 RED
- [x] T1 编写 `docs/system/workspace/scripts/tests/test-github-search-transport-fallback.py`
- [x] T2 当前代码上确认 AT-001/AT-002 RED 并记证据

## S2 实现
- [x] T3 `search_raw_issue` GraphQL 失败→REST 搜索回退
- [x] T4 REST 也失败→返回 None；REST 确认空→空 matches

## S3 GREEN + 回归
- [x] T5 四项 unittest 全绿、既有 adapter 测试不回归
- [x] T6 写回 pre-tests 证据与 progress

## S4 Closeout
- [x] T7 pr-create-guarded → pr-review-guarded → pr-merge-guarded → wt-close
