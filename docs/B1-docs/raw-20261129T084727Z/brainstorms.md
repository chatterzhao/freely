---
b1_id: B1-20261129T084727Z
phase_state: completed
source_raw: raw-20261129T084727Z
source_url: https://github.com/chatterzhao/freely/issues/4775
produced_candidate: C-20261129T084727Z-A
created_at: 2026-12-07
---

# B1_IBM: fix — B2 references a missing testing evidence ladder PRD

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉
- 关键词族表（≥3 组）:
  - 目标路径 `testing-evidence-ladder/testing-evidence-ladder-and-gate-mapping/prd.md` → 三处引用（issue-materialization-checklist.md:255、prd-quality-bar.md:85、ibm-completion-gate.md:78），路径不存在。
  - 现有真源 `testing-evidence-ladder-and-gate-mapping.md` / `prd.md` / `red-green` → `docs/B2-docs/ibm/red-green/raw-20260325T033300Z/`（prd.md、issues/testing-evidence-ladder-and-gate-mapping.md）。
  - 五级 ladder 语义 `Script regression / Integration / End-to-end / Application-native / Protected-env` → 现有 `prd.md` 完整覆盖。
- 怀疑多份文档: 是——「B2 参考文档的引用路径」与「实际能力真源路径」漂移。
- 三类分层表:
  - 当前生效实现（能力真源）: `docs/B2-docs/ibm/red-green/raw-20260325T033300Z/prd.md`（完整覆盖五级 + 门禁映射）。
  - 历史局部文档: 三处 B2 reference 文件的代码块引用（已过期）。
  - 当前权威恢复点: 上述 prd.md（能力目录）。
- 矛盾清单: 引用路径 `docs/B2-docs/testing-evidence-ladder/...` 不存在，而真源在 `docs/B2-docs/ibm/red-green/raw-20260325T033300Z/prd.md`。
- 二元决策: 继续（方向：三处引用改指 canonical 现有 prd.md；加链接路径回归测试，防止再漂移）。

### 外部锚点（引用原文，至少两类）:
- 设计文档（三处引用原文）: `issue-materialization-checklist.md:255`「Refer to \`docs/B2-docs/testing-evidence-ladder/testing-evidence-ladder-and-gate-mapping/prd.md\` for:」。
- 既有能力真源: `docs/B2-docs/ibm/red-green/raw-20260325T033300Z/prd.md`「Freeze the testing evidence ladder names, escalation rules, and completion/retirement gate mapping」。
- 现有相关产物: `docs/B2-docs/ibm/red-green/raw-20260325T033300Z/issues/testing-evidence-ladder-and-gate-mapping.md`。
- 判定（五选一）: **实现偏差**——能力真源存在但引用路径漂移指向缺失文件。
- 与既有断言的冲突: 无。改引用不改语义。
- 影响面: 三个 B2 reference 文件；新增回归测试。

## 0.1 全局适配反思（四问）
- Q1 类别: 治理元数据修复（文档引用路径恢复）。
- Q2 职责边界: B2 reference 文件是引用者；能力真源拥有五级 ladder 语义的最终判定。
- Q3 结构性冲突: 无。改引用到既有真源，不复制语义。
- Q4 门禁失配: 静态链接存在性无门禁 → 用回归测试补齐。

## Input
- raw issue `raw-20261129T084727Z`（GitHub #4775），kind=fix。
- 现象：三个 B2 reference 文档让 agent 消费 `docs/B2-docs/testing-evidence-ladder/.../prd.md`，该路径不存在，agent 无法打开声明的证据阶梯真源。

## Problem
三处引用指向不存在的测试阶梯 PRD 路径；真源在 `docs/B2-docs/ibm/red-green/raw-20260325T033300Z/prd.md`。

## Brainstorm
### Option A: 三处引用改指 canonical 现有 prd.md；加链接路径回归测试
- 优点：最小、保留既有真源、语义不变；测试防再漂移。
### Option B: 在声明路径物化一份稳定文档
- 缺点：引入第二个真相（复制语义），与真源分裂。
### Option C: 移动真源到声明路径
- 缺点：破坏既有 raw-keyed 目录结构，影响面大。

## Decision: Option A
- 理由：引用应指向唯一真源；改引用 + 回归测试最小且根治。B 复制语义（第二套真相），C 重构目录，均不采纳。

## Candidate
- candidate_id: C-20261129T084727Z-A
- status: promoted
- milestone: M-20261129T084727Z-A
- design_verdict: 实现偏差