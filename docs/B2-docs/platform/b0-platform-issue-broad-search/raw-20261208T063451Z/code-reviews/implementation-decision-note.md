---
issue_id: I-20261208T063451Z-A
issue_path: docs/B2-docs/platform/b0-platform-issue-broad-search/raw-20261208T063451Z/issues/I-20261208T063451Z-A.md
phase_state: done_b2_ibm
---
- issue_id: I-20261208T063451Z-A
- issue_path: docs/B2-docs/platform/b0-platform-issue-broad-search/raw-20261208T063451Z/issues/I-20261208T063451Z-A.md
## Implementation Decision Note
- decision: 新增平台无关检索意图编译与跨平台 open issue 搜索，扩展 B1 §0 为平台广搜 + claim + 三态治理 + 治理动作追问。
- why_this: 平台差异（GitHub AND/OR 限定符 vs Gitee 空格 OR + 独立参数）不能共用同一 q；B0 缺平台维度导致重复立项。
- alternatives_considered: 直接复用 search_raw_issue（只能按 raw-key，不能关键词广搜）；把平台差异写进 SKILL（不可执行、不可测试）。
- boundary_non_goals: 不改身份检索；不重做本地广搜；不做平台写操作；不新增硬门禁。
- residual_risk: 平台搜索结果受 API 限流影响；unknown 显式上报而非空结果。
