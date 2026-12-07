# PRD: GitHub raw 搜索传输健壮性

## Goal
让 GitHub raw 副本搜索在网络/GraphQL 抖动时不伪造“副本不存在”，从而避免 guarded PR 链路被假拦截。

## Why Now
吃狗粮推进 raw-20261204T130216Z 时，pr-create-guarded 被 `github: missing — raw key not found` 反复拦截 5+ 次；同一时刻直接查询能返回 #4936，错误来自 TLS handshake timeout。已登记 P1 raw。

## Product Surface
- 运行面：`docs/system/workspace/scripts/sync/platform-adapter.py` 的 `GitHubHandler.search_raw_issue`。
- 测试面：新增 stub 单测；既有 REST 回退测试作回归基线。
- 治理面：B1/B2 文档、milestones。

## Non-Goals
- 不改门禁 fail-fast 语义，不改 `_discover_one` / `_retry_read`。
- 不改 Gitee handler；不重构 adapter。

## Non-Negotiables
- 只有“读成功且确认无匹配”才能返回空 matches；传输失败必须 None。
- `is_identity_title` 身份过滤必须保留（#4743）。
- 复用既有 `gh api --paginate --slurp` REST seam，不新增依赖。

## Context Pack
platform-adapter.py:463-490（现状）；:1414-1430（unknown vs missing 契约）；:603-640（REST 先例）；test-platform-adapter-github-rest-fallback.py（回退测试 seam）；worktree-common.sh fail-fast。

## Decomposition Tree
1. RED：stub 复现 GraphQL rc≠0 → 当前返回空 matches（伪 missing）。
2. dev：补 REST 回退 + 传输失败返回 None。
3. GREEN：回退命中、双失败→None、确认空→空 matches、_discover_one 分类、既有回归。

## Prototype Path
在单测里 stub `pa.subprocess.run`：GraphQL 返回 1 + TLS timeout，REST 返回含 `[RAW-key]` 的 issue → 断言 `search_raw_issue` 返回该 issue。

## Eval Plan
| 面 | environment | evidence | failure signal | handling |
|---|---|---|---|---|
| unit | feature-local | stub 单测输出 | 返回空 matches 而非命中/None | 回 dev |
| integration | test-pre-merge | `_discover_one` 分类断言 | unknown 被判 missing | 回 dev |
| end-to-end | premerge | 既有 adapter 测试 + 真实搜索可读性 | 回归失败 | 回 dev |
| real-environment | 隔离 | 真实 gh 搜索（网络允许时） | transport error | 记录 degraded |

## Execution Slices
S1 RED；S2 实现；S3 GREEN + 回归。

## Revisit Triggers
GitHub 取消 GraphQL 或 search 端点语义变化。

## Dev-Loop Handoff
owner issue `I-20261207T055200Z-A`；pre-tests `verification/pre-tests.md`；先 RED 再写代码。
