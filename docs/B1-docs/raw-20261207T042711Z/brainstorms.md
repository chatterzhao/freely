---
b1_id: B1-20261207T042711Z
phase_state: completed
source_raw: raw-20261207T042711Z
source_url: https://github.com/chatterzhao/freely/issues/4925
produced_candidate: C-20261207T042711Z-A
created_at: 2026-12-07
---

# B1_IBM: fix — feedback 本地 body 未归一导致对账永久漂移

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉
- 关键词族表（≥3 组）:
  - 本地 H1 `# {title}` → `issue_create_contract.strip_local_h1:123`（platform 投影去掉）；`raw_reconciliation._body`（未去掉）。
  - 重复 header `## {title}` → `strip_repeated_header:146`（幂等投影）。
  - 对账归一 `canonical_projection/_body` → `raw_reconciliation.py`（只归一 comment/governance/updated）。
- 怀疑多份文档: 是——「platform_body 渲染（去 H1）」与「reconcile 归一（未去 H1）」两套逻辑不同源。
- 三类分层表:
  - 当前生效实现: platform_body 去 H1；raw_reconciliation 未去。
  - 历史局部文档: #4653（H1 重复问题的 platform 侧修复，背景）。
  - 当前权威恢复点: platform_body 的 strip_local_h1 语义。
- 矛盾清单: platform_body 渲染时 strip H1，reconcile 比较时未 strip，feedback 本地 body 与平台投影结构性不平。
- 二元决策: 继续（方向：raw_reconciliation._body 内联同义 strip_local_h1，先归一再比较）。

### 外部锚点（引用原文，至少两类）:
- 投影实现: `issue_create_contract.py:123`「strip_local_h1 — Drop the document's own H1 from the platform projection」。
- 缺陷源码: `raw_reconciliation.py:_body` 只归一 comment/governance/updated，无 H1 strip。
- 判定（五选一）: **实现偏差**——platform 侧已 strip，reconcile 侧漏做。
- 与既有断言的冲突: 无。内联同义 strip 不削弱真 body 分歧检出。
- 影响面: raw_reconciliation._body。

## 0.1 全局适配反思（四问）
- Q1 类别: 治理元数据修复（对账归一）。
- Q2 职责边界: platform_body 拥有投影规则；reconcile 必须用同一套 strip 规则比较。
- Q3 结构性冲突: 无。
- Q4 门禁失配: reconcile 未复用 platform_body 的 strip，导致 feedback 本地 body 永久 diverged。

## Input
- raw issue `raw-20261207T042711Z`（GitHub #4925），kind=fix。
- 现象：feedback 创建的 raw 本地 body 含 H1，platform 投影无 H1，reconcile 报 local content_diverged。

## Problem
raw_reconciliation._body 未内联 platform_body 的 strip_local_h1，local 与 platform 对 feedback 创建的 raw 会结构性不平。

## Brainstorm
### Option A: raw_reconciliation._body 内联同义 strip_local_h1
- 优点：保持 raw_reconciliation 纯函数/无外部 import；最小；直接对齐 platform_body。
### Option B: import issue_create_contract.strip_local_h1
- 缺点：引入 yaml import 链，破坏 raw_reconciliation 的 dependency-free 定位。
### Option C: feedback 生成时不再写 H1
- 缺点：改动 feedback 写路径，且 H1 是有意保留（供本地标题读取）。

## Decision: Option A
- 理由：最小、无新依赖、语义与 platform_body 对齐；避免 import 循环/依赖扩散。

## Candidate
- candidate_id: C-20261207T042711Z-A
- status: promoted
- milestone: M-20261207T042711Z-A
- design_verdict: 实现偏差