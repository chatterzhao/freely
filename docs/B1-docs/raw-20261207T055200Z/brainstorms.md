---
b1_id: B1-20261207T055200Z
phase_state: completed
source_raw: raw-20261207T055200Z
produced_candidate: C-20261207T055200Z-A
created_at: 2026-12-07
---

# B1_IBM: GitHub 搜索传输错误被误判为副本缺失

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉

| 族 | 关键词 | 主要命中 |
|---|---|---|
| 函数 | `search_raw_issue` / `_discover_one` / `_retry_read` | platform-adapter.py:463、:1414、:1395 |
| 门禁 | `missing` / `reconciliation` / `fail-fast` | worktree-common.sh:328-370；raw-reconciliation-gate.py |
| 既有先例 | `_open_issue_records_via_rest` / `GraphQL 504` | platform-adapter.py:603；test-platform-adapter-github-rest-fallback.py |
| raw key | `raw-20261207T055200Z` / `raw-20261204T130216Z` | 本 issue.md；另一 lane 的 PR 回执 |

多份文档交叉：适配层既有 REST 回退只覆盖 `list_open_issue_records`，`search_raw_issue` 没有；只读函数注释声明「Uncertainty is unknown, never missing」，与实现中的误判冲突。

三类分层：
- 当前生效实现：platform-adapter.py:463-490（真相）。
- 历史局部文档：raw-20261201T093053Z（写路径回退先例，仅背景）。
- 权威恢复点：test-platform-adapter-github-rest-fallback.py（回退应如何测试）；worktree-common.sh 的 fail-fast 分类（missing 是事实，必须准确）。

矛盾清单：
1. `_discover_one` 注释要求“不确定→unknown”，但 `search_raw_issue` 在 rc≠0 时返回 `{"matches": []}`，`_retry_read` 视为非 None 即成功 → `_resolve_raw_identity` 判 “not found” → `missing`。
2. 同一 handler 的 `list_open_issue_records` 有 REST 回退，`search_raw_issue` 没有：同类读取两套策略。
3. pr-create-guarded 对 missing fail-fast，不重试；一次 TLS 超时即可假拦截。

二元决策：继续——修 `search_raw_issue`：传输失败返回 None 并补 REST 回退；确认无匹配才返回空 matches。无覆盖者。

### 外部锚点
- 既有代码注释：platform-adapter.py:1415「Read a single platform replica. Uncertainty is `unknown`, never `missing`.」
- 既有测试：test-platform-adapter-github-rest-fallback.py「GraphQL failed twice; the REST fallback is preserved」
- 门禁语义：worktree-common.sh 对 `missing` fail-fast，对 `unknown` 重试。
- raw issue：本 issue.md 现象/根因/期望。

判定：bug（实现偏差：注释与契约要求不确定→unknown，实现把传输失败伪造成事实级 missing）。
与既有断言冲突：无；REST 回退沿用既有 `gh api --paginate --slurp` seam。
影响面：GitHubHandler.search_raw_issue、新增单测；不改门禁、不改变 verified absence 的 missing 语义。

## 0.1 全局适配反思
- Q1 流程能力（平台读取的传输健壮性）。
- Q2 与 `_retry_read` / `_discover_one` 共享职责；handler 拥有“读成功与否”的判定，gate 拥有“事实 vs 不确定”的分类。
- Q3 不会要求每文档一工位；只在单函数内补回退与错误传播。
- Q4 门禁测的是事实级诊断；本轮修的是诊断输入真伪，不改门禁。

## Decision: Option A（传输失败→None + REST 回退）
## Candidate
- candidate_id: C-20261207T055200Z-A
- status: promoted
- milestone: M-20261207T055200Z-A
