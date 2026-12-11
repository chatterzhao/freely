---
b1_id: B1-20261210T130754Z
phase_state: completed
source_raw: raw-20261210T130754Z
source_url: https://github.com/chatterzhao/freely/issues/5340
produced_candidate: C-20261210T130754Z-A
created_at: 2026-12-10
---

# Brainstorms — raw-20261210T130754Z

> 结论：**继续**，单一 candidate `C-20261210T130754Z-A`（wt-create 在认领 doing 前先校验 develop 干净，避免失败留悬挂认领）。

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉

关键词族表（搜 `docs/`、`bin/`、`.freely/`）：

| 关键词族 | 主要命中 |
|---|---|
| 命令名 `wt-create` | `docs/system/workspace/scripts/worktree/wt-create`、`docs/system/workspace/commands.md`、`docs/system/workspace/skills/freely-branch-management/SKILL.md` |
| 机制名 `doing` / `claim-doing` | `docs/system/workspace/scripts/sync/platform-adapter.py:1732`（`claim_doing`）、`docs/system/workspace/scripts/worktree/wt-create:414`（认领块）、`docs/system/workspace/scripts/worktree/wt-close` |
| 字段名 `release-doing` / `doing_status` | `bin/freely`、`platform-adapter.py:1524`（只读查询不得产生占坑副作用）、`docs/system/workspace/scripts/tests/test-doing-status-readonly.py` |
| 门禁名 `dirty` / `primary develop worktree is dirty` | `docs/system/workspace/scripts/worktree/wt-create:1073`、`docs/LAWS.md`、`docs/system/workspace/hooks/pre-commit.sh` |
| 相关 raw key | `raw-20261207T103836Z`（查状态与写入解耦）、`raw-20261210T050149Z`（关闭路径 doing 残留）、`raw-20261206T003924Z`（认领退出码契约） |

怀疑多份文档：是。doing 认领机制同时存在于「运行时脚本真源」（`worktree/wt-create`、`sync/platform-adapter.py`）、「既有回归测试」（`scripts/tests/test-wt-create-claim-exit.py` 等）与「历史 raw 文档」（`docs/B1-docs/raw-20261207T103836Z/`）。不能只读历史文档就下结论。

三类分层表：

- 当前生效实现：`docs/system/workspace/scripts/worktree/wt-create`（认领在 414-473 行，develop 同步/脏检查在 1051-1079 行）、`docs/system/workspace/scripts/sync/platform-adapter.py`（`wt-claim-decision` / `claim_doing` / `release_doing`）。权重：现状。
- 历史局部文档：`docs/B1-docs/raw-20261207T103836Z/brainstorms.md`（查状态与写入解耦的早期设计）。权重：仅背景。
- 当前权威恢复点：`docs/system/workspace/scripts/tests/test-wt-create-claim-exit.py`（`release-doing` 必须在失败提示中被引用）、`raw-20261210T130754Z/issue.md`（本 bug 的复现与期望）。权重：判定依据。

矛盾清单：`wt-create` 注释称「认领是最先的平台动作之一」，而 `platform-adapter.py:1524` 注释称「查询不得产生占坑副作用」。两者不矛盾但顺序失配——认领（写）被放在一个可能失败的前置校验（develop 同步）之前，导致写操作无法在失败时回滚。历史 raw 文档只覆盖「查询不占坑」，未覆盖「写在失败前」这一新情形。

平台 open issue 广搜（`platform-adapter.py search-all doing dirty wt-create`）：

| platform | issue_id | 可证伪断言 | 验证结果 | 治理动作 |
|---|---|---|---|---|
| github | 5340 | wt-create 认领早于 dirty 检查，失败留悬挂认领 | 支持（源码 414 vs 1073 + 本轮实测） | 本 raw 为唯一 owner，继续 |
| gitee | IL1TV8（raw-20261210T050149Z） | issue 关闭路径未统一释放 doing | 未决（关单路径，与本 raw 的开单前置路径不同） | 部分覆盖：保留各自 issue；本 raw 只修「开工位前置检查顺序」，关单路径由其 owner 处理 |
| gitee | IL1W66 | wt-adopt-pr ROOT_DIR 混用 | 无关命中 | 不动作 |
| gitee | IL1WIT | init 未调 tooling sync | 无关命中 | 不动作 |

二元决策：**继续**。证据：github #5340（https://github.com/chatterzhao/freely/issues/5340）、gitee IL1Z4R；`sed -n '414,473p'` 与 `sed -n '1051,1079p' docs/system/workspace/scripts/worktree/wt-create` 的顺序对比。

### 外部锚点（引用原文，至少两类）

- 当前实现：`docs/system/workspace/scripts/worktree/wt-create:1073`「`ERROR: primary develop worktree is dirty; refusing to sync develop`」——失败发生在认领之后。
- 当前实现：`docs/system/workspace/scripts/worktree/wt-create:423`「`wt-create: 认领检查（只读 doing-status → 决策）...`」——认领是「最先的平台动作之一」。
- 既有测试：`docs/system/workspace/scripts/tests/test-wt-create-claim-exit.py:118`「`self.assertIn("release-doing", out)`」——失败路径必须给出回滚提示。
- 契约注释：`platform-adapter.py:1524`「`must never write: an eager claim-doing used as a query used to acquire the ...`」——写操作必须谨慎。
- raw issue：`raw-20261210T130754Z/issue.md`「期望：先校验 develop 干净 / 可同步，再认领 doing；或工位创建失败时自动回滚」。

### 判定（五选一）

- **bug**：不是设计错误（契约要求「写前先查、失败可回滚」），不是能力缺失（adapter 已提供 `wt-claim-decision`、`release-doing`）。是 wt-create 的流程编排把写操作放在了可能失败的前置检查之前。

### 与既有断言的冲突

- 无。把 dirty 校验提前只会减少不必要的认领，不削弱任何门禁；`release-doing` 提示仍保留给其他失败路径。

### 影响面

- `docs/system/workspace/scripts/worktree/wt-create`：在认领块前增加只读 dirty 预检（仅当主工位 checkout 的是 develop 时）。
- 新增 RED 测试：模拟 develop dirty + 无认领，断言 wt-create 在认领前退出且 doing-status 为 false。
- 不改 `platform-adapter.py` 的认领/释放契约。

## 0.1 全局适配反思（四问）

- Q1 类别：流程能力（工位创建的副作用顺序）。
- Q2 职责边界：与 `platform-adapter` 的 doing 认领机制共享职责；最终判定仍归 wt-create 的编排，本变更只调整顺序，不改 adapter 语义。
- Q3 结构性冲突：无反设计；不要求额外工位或额外 IBM 流程。
- Q4 门禁失配：现有 `test-wt-create-claim-exit` 测的是认领退出码，本轮新增「前置校验先于认领」维度；两者互补，不是放宽门禁。

## Input

- raw issue `raw-20261210T130754Z`，github #5340 / gitee IL1Z4R，severity P1。
- 现场证据：前一轮 dogfood 中 `freely init` 追加 AGENTS.md 使 develop dirty，wt-create 认领成功但报 dirty 中止，留下悬挂 doing；需手工 `release-doing` 才能重试。

## Problem

`wt-create` 在校验「主 develop 工作树是否干净、能否同步」之前就完成 doing 认领（平台标签 + 本地归属）。当 develop 不干净时，脚本以 `ERROR: primary develop worktree is dirty` 退出，但已写入的认领未回滚。结果：该 raw issue 被标记为其他会话/设备占用，任何会话都无法再开工位，bootstrap 第一步即卡死。

## Brainstorm

### Option A（采用）：认领前增加只读 dirty 预检（fail fast）

- 在认领块之前，仅当主工位 checkout 分支为 develop 且 `git diff`/`git diff --cached` 非空时，直接输出既有错误并退出，不触发认领。
- 保留现有 1073 行检查作为兜底（防御性重复）。
- 优点：改动最小、语义直观、与既有错误文案一致；不触碰 adapter；无网络副作用。
- 缺点：只覆盖 develop dirty 这一种失败；其他后续失败仍可能留认领（属另一类问题，可由 B 方案的后续 issue 承接）。

### Option B（否决）：所有失败路径自动回滚认领

- 在 wt-create 的每个 `exit 1` 前统一调用 `release-doing`。
- 缺点：失败点十余处，回滚本身可能失败并掩盖原错误；需要区分「本会话认领」与「他人认领」，复杂度高；超出本 raw 的最小边界。

### Option C（否决）：把整段 develop 同步（含 fetch/update-ref）移到认领前

- 缺点：在认领前引入网络与 ref 写操作；若同步失败同样留下不一致；改动面大且与「认领是最先的平台动作」约定冲突。

## Decision: Option A

理由：用最小的前置只读检查消除「写后失败」的因果链，保持 adapter 契约不变，错误文案与现有行为一致，便于 RED 测试精确验证。Option B 作为独立后续改进记录，不混入本修复。

## Candidate

- candidate_id: C-20261210T130754Z-A
- status: promoted
- milestone: M-20261210T130754Z-A
