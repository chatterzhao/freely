---
b1_id: B1-20261207T035240Z
phase_state: completed
source_raw: raw-20261207T035240Z
source_url: https://github.com/chatterzhao/freely/issues/4917
produced_candidate: C-20261207T035240Z-A
created_at: 2026-12-07
---

# B1_IBM: fix — pre-commit pretests-gate 误扫外源 develop 债务阻断 merge

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉
- 关键词族表（≥3 组）:
  - 钩子 `pre-commit.sh` → `docs/system/workspace/hooks/pre-commit.sh`（pretests-gate --staged-only 调用在 360 附近）。
  - merge 判定 `MERGE_HEAD` → `pre-commit.sh:220,243,303`（已用于 test-pre-merge 与 main/develop 分支，但 fix/feature 的非 primary worktree 段未覆盖）。
  - 门禁 `pretests-gate --staged-only` → 扫描 staged 树的 completed issue 前置证据。
- 怀疑多份文档: 是——「pre-commit（非 primary worktree 段）」与「pretests-gate --staged-only（无条件扫描整 staged 树）」。
- 三类分层表:
  - 当前生效实现: pre-commit.sh 非 primary worktree 段无条件跑 pretests-gate。
  - 历史局部文档: raw-20261130T135652Z 的不完整 pre-tests（外源债务，背景）。
  - 当前权威恢复点: MERGE_HEAD 语义（merge 完成提交）。
- 矛盾清单: test-pre-merge/main/develop 分支已按 MERGE_HEAD 分支处理，唯独 fix/feature 非 primary worktree 段未处理 MERGE_HEAD，导致 merge 完成提交重扫整个 staged 树。
- 二元决策: 继续（方向：fix/feature 非 primary worktree 段，merge 完成（MERGE_HEAD 存在）时跳过 pretests-gate --staged-only）。

### 外部锚点（引用原文，至少两类）:
- 缺陷源码: `pre-commit.sh:359-372`（precheck-governance-merge-gate 后无条件 `pretests-gate --staged-only`）。
- 既有实现: `pre-commit.sh:243,303`「if git rev-parse -q --verify MERGE_HEAD ... then」——MERGE_HEAD 已用于其它分支。
- 判定（五选一）: **实现未完成**——截断不完整：fix/feature 段缺少 merge 分支。
- 与既有断言的冲突: 无。跳过 merge 重扫不削弱 feature 自身 completion 的正常提交门禁。
- 影响面: pre-commit.sh 非 primary worktree 段。

## 0.1 全局适配反思（四问）
- Q1 类别: 流程能力（门禁作用域）。
- Q2 职责边界: pre-commit 管非 merge 提交；merge 完成应由 pre-merge-commit 管（protected 分支）或直接放行（feature 同步 develop）。
- Q3 结构性冲突: 无。
- Q4 门禁失配: pretests-gate 在 merge 完成提交上重扫 foreign content，唯一在冲突的维度是「staged 树比本分支 diff 大」。补 MERGE_HEAD skip 即可。

## Input
- raw issue `raw-20261207T035240Z`（GitHub #4917），kind=fix。

## Problem
feature worktree 完成 merge（git commit 完成冲突）时，pre-commit 的 pretests-gate --staged-only 重扫整个 staged 树（含 develop 合入的外源 issue 文档），foreign completed issue 不完整 pre-tests 被误判为本分支阻断。

## Brainstorm
### Option A: fix/feature 非 primary 段加 MERGE_HEAD skip（merge 完成时不跑 pretests-gate）
- 优点：最小、对齐既有 MERGE_HEAD 用法；feature 自身 completion 正常提交仍门禁。
### Option B: pretests-gate 内部按 merge-base 作用域
- 缺点：gate 需访问 git diff，跨层复杂。
### Option C: 移除 pre-commit 的 pretests-gate，只靠 pr-merge-guarded
- 缺点：削弱正常提交的前沿拦截。

## Decision: Option A
- 理由：最小且对齐既有 MERGE_HEAD 分支；不削弱正常提交门禁。

## Candidate
- candidate_id: C-20261207T035240Z-A
- status: promoted
- milestone: M-20261207T035240Z-A
- design_verdict: 实现未完成