---
b1_id: B1-20261201T064305Z
phase_state: completed
source_raw: raw-20261201T064305Z
source_url: https://github.com/chatterzhao/freely/issues/4791
produced_candidate: C-20261201T064305Z-A
created_at: 2026-12-07
---

# B1_IBM: fix — raw 对账 phase_state/canonical 表行假漂移

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉
- 关键词族表（≥3 组）:
  - 投影行 `updated` / `phase_state` / `canonical` → `lifecycle/raw_reconciliation.py:35-36`（仅 updated 有占位符）。
  - body 渲染 `platform_body` → `sync/issue_create_contract.py`（frontmatter 实时渲染表行）。
  - 严格比较 `_body` → `raw_reconciliation.py:80-90`（updated 占位、其余严格）。
  - 现有测试 `test-updated-row-reconciliation.py`（updated 行范式）、`test-raw-replica-body-cap.py`。
- 怀疑多份文档: 是——「frontmatter（唯一真相）」与「本地 body 表（创建时一次生成，不随 promotion 重写）」与「平台 body（实时投影）」三者漂移。
- 三类分层表:
  - 当前生效实现: `raw_reconciliation.py` `_body`（updated 占位、phase_state/canonical 严格）。
  - 历史局部文档: issue 正文里 raw-20261201T042749Z 的 receipt（背景）。
  - 当前权威恢复点: frontmatter（phase_state/canonical_issue_path 真源）+ 独立 state 字段（open/closed）。
- 矛盾清单: 只把 updated 当投影，phase_state/canonical 仍是严格，导致 absorbed 后平台 body 一旦重建即永久假漂移。
- 二元决策: 继续（方向：phase_state/canonical 也按投影行归一化；真 open/closed 分歧仍由 state 字段检出；回归测试钉住）。

### 外部锚点（引用原文，至少两类）:
- 缺陷源码: `raw_reconciliation.py:34`「Every other table row — including phase_state and created — stays strict」。
- 既有实现: `raw_reconciliation.py:35-36` 对 updated 的占位符处理。
- 既有契约: `raw_reconciliation.py:105-106` state → lifecycle_state（open/proposed → open，closed/absorbed/dropped → closed，独立字段）。
- 判定（五选一）: **实现偏差**——阶段/路径变更只改 frontmatter，本地表不重写，但对账把 phase_state/canonical 表行当严格内容。
- 与既有断言的冲突: 有——既有 `test-updated-row-reconciliation.py` 断言 phase_state 表行漂移仍分叉，需与修复一致地反转该断言。
- 影响面: `raw_reconciliation.py` 归一化；`test-updated-row-reconciliation.py` 断言；新增回归测试。

## 0.1 全局适配反思（四问）
- Q1 类别: 治理元数据修复（对账假漂移）。
- Q2 职责边界: frontmatter 拥有 phase_state/canonical 真值；`state` 字段拥有 open/closed 语义；body 表行只是投影。
- Q3 结构性冲突: 无。按字面把投影行归一化不会反设计。
- Q4 门禁失配: 对账把「投影值」与「稳定内容」同权重比较，导致与 frontmatter 真值维度不一致；修复对齐 updated 范式即可。

## Input
- raw issue `raw-20261201T064305Z`（GitHub #4791），kind=fix，severity=P1。
- 现象：absorbed 后 pr-create Step 0b 反复 content_diverged；platform body phase_state/canonical 为 absorbed/I-...，本地表仍 proposed/none。

## Problem
`_body` 只把 updated 行当投影，phase_state/canonical 行仍严格比较，而本地表自创建后不再随 promotion 重写，导致平台 body 重建后永久假漂移。

## Brainstorm
### Option A: phase_state/canonical 行也按投影归一化（要求行存在、值占位符）；真 open/closed 仍由 state 字段检出
- 优点：与 updated 一致；最小；真分歧不丢（state 字段独立）。
### Option B: promotion/phase 变更时统一重写本地表
- 缺点：改动多处写路径，影响面大。
### Option C: 对账忽略整个元数据表
- 缺点：过宽，弱化其他行的严格比较。

## Decision: Option A
- 理由：与既有 updated 范式一致，最小且根治；state 字段已独立承载真 open/closed 分歧，不削弱检出。B/C 过宽或影响面大。

## Candidate
- candidate_id: C-20261201T064305Z-A
- status: promoted
- milestone: M-20261201T064305Z-A
- design_verdict: 实现偏差