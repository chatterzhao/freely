---
issue_id: I-20261210T112340Z-A
issue_path: docs/B2-docs/platform-sync/b0-broad-search/raw-20261210T112340Z/issues/I-20261210T112340Z-A.md
phase_state: done_b2_ibm
---

- issue_id: I-20261210T112340Z-A
- issue_path: docs/B2-docs/platform-sync/b0-broad-search/raw-20261210T112340Z/issues/I-20261210T112340Z-A.md

## Implementation Decision Note
- decision: 补 shutil import；search_all_platform_open_issue 对 found 做 list/ dict 类型守卫，异常平台记 unknown。
- why_this: 函数 docstring 已定义 unknown 契约；最小边界守卫即可恢复，不改 handler 契约。
- alternatives_considered: 只补 import——仍会因平台异常整体崩溃，否决；改所有 handler 返回类型——扩散到平台层，否决。
- boundary_non_goals: 不改 B1 skill；不重构平台 handler；不改 scan 分类。
- residual_risk: 平台 handler 未来若返回非 list 结构，仍需在此边界防御；本轮按现有契约实现。
