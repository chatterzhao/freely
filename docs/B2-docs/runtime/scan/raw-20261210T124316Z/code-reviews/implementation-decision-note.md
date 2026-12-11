---
issue_id: I-20261210T124316Z-A
issue_path: docs/B2-docs/runtime/scan/raw-20261210T124316Z/issues/I-20261210T124316Z-A.md
phase_state: done_b2_ibm
---

- issue_id: I-20261210T124316Z-A
- issue_path: docs/B2-docs/runtime/scan/raw-20261210T124316Z/issues/I-20261210T124316Z-A.md

## Implementation Decision Note

- decision: 在 `list_all_worktrees()` 的 porcelain 解析中按条目跟踪 `prunable` 标记并校验 `path.is_dir()`，只返回健康工位；`find_worktree()` 改为复用该结果，不再重复解析。
- why_this: git 的 prunable 行是工位注册失效的权威信号；在单一解析点消费它可同时修掉 scan 索引与 find_worktree 的漂移，且保持 scan 只读。
- alternatives_considered: 在 `wt_by_raw` 索引处过滤（find_worktree 仍被污染，否决）；scan 前自动 `git worktree prune`（引入副作用，否决）。
- boundary_non_goals: 不自动 prune、不改 scan 输出 schema 与 station 判定、不改治理规则、不为过门禁放宽 gate。
- residual_risk: porcelain 行顺序在不同 git 版本可能变化；新解析按 `worktree` 边界 flush，不依赖 HEAD/branch 顺序，降低该风险；测试中同时验证 branch 元数据可被正确读取。
