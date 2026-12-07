# Implementation Decision Note — I-20261207T055200Z-A

- issue_id: I-20261207T055200Z-A

## Implementation Decision Note

- decision: `GitHubHandler.search_raw_issue()` 在 `gh issue list` 返回非零 rc 时 `return None`；rc==0 时才解析 matches。
- why_this: None 让 `_retry_read` 重试、耗尽后由 `_discover_one` 报 `unknown`（sync-debt），不再落成事实级 `missing` 硬拦截；真空匹配仍返回空 matches 保持真缺失语义。
- alternatives_considered: (1) 返回带 error 的 unknown dict——需改 _discover_one 消费约定，影响面大；(2) search 内加 REST 回退——范围扩大，留后续。
- boundary_non_goals: 不改 _retry_read/_discover_one；不加 REST 回退。
- residual_risk: 若 GH GraphQL 长期不可用，会持续记 sync-debt，需要人工处理——但比假 missing 诚实。
- verdict: pass
