---
issue_id: I-20261207T055200Z-A
issue_path: docs/B2-docs/gate/github-search-transport-fallback/raw-20261207T055200Z/issues/I-20261207T055200Z-A.md
phase_state: done_b2_ibm
---

- issue_id: I-20261207T055200Z-A
- issue_path: docs/B2-docs/gate/github-search-transport-fallback/raw-20261207T055200Z/issues/I-20261207T055200Z-A.md

## Implementation Decision Note

- decision: GitHubHandler.search_raw_issue 在 GraphQL 失败时回退 REST 搜索；REST 也失败返回 None；仅确认空结果返回空 matches。
- why_this: 与同一 handler 既有 `_open_issue_records_via_rest` 保持一致；`_retry_read`/`_discover_one` 契约要求不确定→unknown，传输失败不得伪造 missing。
- alternatives_considered: 只重试 GraphQL（网络抖动仍失败）；把空 matches 视为 unknown（会掩盖真实缺失，破坏门禁事实判定）；改门禁（越界）。
- boundary_non_goals: 不改门禁、Gitee handler、verified absence 语义；不重构 adapter。
- residual_risk: REST 搜索结果分页/索引延迟仍可能短暂为空；此时返回 confirmed-empty（missing），属平台真实投影，需由下游重试策略处理。
