---
b1_id: B1-20261207T055200Z
phase_state: completed
source_raw: raw-20261207T055200Z
source_url: https://github.com/chatterzhao/freely/issues/4944
produced_candidate: C-20261207T055200Z-A
created_at: 2026-12-07
---

# B1_IBM: fix — GitHub GraphQL 传输错误被误判为 raw 副本缺失

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉
- 关键词族表（≥3 组）:
  - 搜索入口 `search_raw_issue` → `platform-adapter.py:463`（GitHubHandler）；`:851`（GiteeHandler）。
  - 判读 `_discover_one` / `_retry_read` / `_resolve_raw_identity` → `platform-adapter.py:1382-1445`。
  - 传输失败语义 `unknown` / `degraded` / `sync-debt` → `_TERMINAL_MARKERS`、`_retryable`、`discover_raw_replicas`。
- 怀疑多份文档: 是——「search 的读语义」与「_discover_one 的 missing/unknown 映射」。
- 三类分层表:
  - 当前生效实现: GitHubHandler.search_raw_issue rc!=0 时仍返回 `{"matches": []}`（缺陷）。
  - 历史局部文档: issue 正文的 TLS 超时复现（背景）。
  - 当前权威恢复点: `_retry_read`（非 None 即成功 + 重试）+ `_discover_one`（missing 仅在读成功且确认无匹配）。
- 矛盾清单: `_discover_one` 注释声称「Uncertainty is unknown, never missing」，但 search 的 rc!=0 被转成空匹配，又被判 missing。
- 二元决策: 继续（方向：search_raw_issue 在 rc!=0 返回 None；真空匹配保留 missing；补回归测试）。

### 外部锚点（引用原文，至少两类）:
- 缺陷源码: `platform-adapter.py:479-491` 未检查 `result.returncode`，rc!=0 时 `return {"matches": candidates}` 其中 candidates 为空。
- 权威语义: `platform-adapter.py:1416`「Read a single platform replica. Uncertainty is unknown, never missing」。
- 既有实现: `_retry_read`（value is None 才重试）；`_discover_one`（`if "not found" in identity_error: status=missing`）。
- 判定（五选一）: **实现偏差**——读语义承诺 unknown，实现把传输失败落成 missing。
- 与既有断言的冲突: 无。修复让传输失败走 unknown 重试，不削弱真 missing 检出。
- 影响面: platform-adapter.py search_raw_issue。

## 0.1 全局适配反思（四问）
- Q1 类别: 流程能力（平台读语义正确性）。
- Q2 职责边界: search_raw_issue 拥有「读成功/读失败/无匹配」三态判定；_discover_one 消费它。
- Q3 结构性冲突: 无。
- Q4 门禁失配: gate 对 missing fail-fast 不重试，传输失败被伪造成 missing 即假拦截；修复对齐 unknown/重试语义。

## Input
- raw issue `raw-20261207T055200Z`（GitHub #4944），kind=fix，severity=P1。
- 现象：gh issue list TLS 超时，search_raw_issue 返回空 matches，被 _discover_one 判 missing，pr-create 硬拦截（重复 5+ 次）。

## Problem
GitHubHandler.search_raw_issue 未区分「读失败」与「确认无匹配」，rc!=0 落成空 matches → missing。

## Brainstorm
### Option A: rc!=0 return None（走 retry/unknown），rc==0 空匹配才返回 matches=[]（真 missing）
- 优点：最小、对齐 unknown/retry 语义。
### Option B: return 带 error 的 unknown dict
- 缺点：需改 _discover_one 消费约定，影响面大。
### Option C: 在 search 内部加 REST 回退
- 优点：issue 建议之一。缺点：范围扩大，可作后续 enhancement。

## Decision: Option A
- 理由：最小、直接对齐 `_retry_read`（None 触发重试）与 `_discover_one`（unknown 而非 missing）。REST 回退留作后续。

## Candidate
- candidate_id: C-20261207T055200Z-A
- status: promoted
- milestone: M-20261207T055200Z-A
- design_verdict: 实现偏差