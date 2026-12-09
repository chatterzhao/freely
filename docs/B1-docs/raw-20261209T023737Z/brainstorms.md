---
b1_id: B1-20261209T023737Z
phase_state: completed
source_raw: raw-20261209T023737Z
source_url: https://gitee.com/zhaoquan/freely/issues/IL1I5N
produced_candidate: C-20261209T023737Z-A
created_at: 2026-12-09
---

# B1_IBM: pr-create 按 raw key 检测已存在 PR 并阻塞引导

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉
- 关键词族表（≥3 组；搜 docs/ bin/ .freely/）:
  - 命令名 `pr-create-guarded` → `bin/pr-create-guarded`、`docs/system/workspace/scripts/worktree/pr-create-guarded`
  - 机制名 `classify_branch` / `plan_platform_updates` / `recovery_for_plan` → `docs/system/workspace/scripts/sync/pr_lifecycle.py`
  - 函数名 `guarded_pr_update` / `ensure_pr` / `fetch_branch_head` → `docs/system/workspace/scripts/sync/platform-adapter.py`
  - 命令名 `wt-adopt-pr`（duplicate 检测）→ `docs/system/workspace/scripts/worktree/wt-adopt-pr`、`bin/wt-adopt-pr`
  - raw key `20261209T023737Z` → `docs/B1-docs/raw-20261209T023737Z/issue.md`
- 怀疑多份文档: 是——PR 生命周期逻辑分散在 shell 封装（pr-create-guarded）、纯规划（pr_lifecycle.py）、平台适配（platform-adapter.py）、收养命令（wt-adopt-pr）四处，必须交叉读，不能只读一处。
- 三类分层表:
  - 当前生效实现: `docs/system/workspace/scripts/sync/pr_lifecycle.py`、`docs/system/workspace/scripts/sync/platform-adapter.py`、`docs/system/workspace/scripts/worktree/pr-create-guarded`（现状权重）
  - 历史局部文档: `docs/B2-docs/git-worktree/branch-pr/raw-20260629T*`、`raw-20260701T*`（仅背景，不能当现状）
  - 当前权威恢复点: `AGENTS.md`、`docs/CONSTITUTION.md`、`docs/LAWS.md`、`docs/CROSS_PLATFORM_CONTRACT.md`（当前真相）
- 矛盾清单: `wt-adopt-pr` 的 duplicate 检测只按「已 merged 的 PR」判重；`platform-adapter.ensure_pr` 只按「完整分支名 + base」查 open PR。两处都未以 raw key 为身份做「全状态、跨 slug」的全局可见性检查——这正是本 issue 的缺口，无文档冲突，而是能力缺口。
- 二元决策: 继续（方向：在 pr-create 封装内、push 之前，新增按 raw key 的全 PR 可见性检查与处置引导；与既有 classify_branch / wt-adopt-pr 衔接，不重复实现）

### 外部锚点（引用原文，至少两类）:
  - 设计文档: `docs/B1-docs/raw-20261209T023737Z/issue.md`「按 **key** 查双平台所有 PR（state=all：open/merged/closed），匹配判据：PR 的 head ref **含该 key**（不是完整名相等）」
  - 既有验收测试: `docs/system/workspace/scripts/tests/test-command-lifecycle-pr-update.py`（覆盖 `guarded-pr-update` 分支状态与动作）
  - 门禁源码注释/理由: `pr_lifecycle.py`「Recovery text is a single source of truth: the same plan that decided fail-closed must also decide which hint the operator gets (#4250)」——引导必须与判定同源
  - 既有同类实现: `wt-adopt-pr`「reject duplicate PRs (same raw-key already merged → close instead)」——已有按 raw-key 判重的先例
- 判定（五选一，必须给证据）: 实现不完整。现有实现只按完整分支名/merged 状态判重，缺「raw key 全局可见性 + 自身/他人归属判定 + 处置引导」。
- 与既有断言的冲突: 无。本变更是**增强**（新增检查层），不推翻 classify_branch / plan_platform_updates 的既有 fail-closed 语义。
- 影响面: `guarded_pr_update` 流程（push 前新增检查 A）、`pr_lifecycle.py`（新增纯函数 assess/guidance）、`pr-create-guarded` 输出层（打印引导）；不放宽任何既有门禁。

## 0.1 全局适配反思（四问）
- Q1 类别: 流程能力（pr-create 封装的防重复 PR 能力增强）。
- Q2 职责边界: 与 `wt-adopt-pr` 的 duplicate 检测、`pr_lifecycle.classify_branch` 共享职责；最终判定权归 `guarded_pr_update`（pr-create 封装）；`wt-adopt-pr` 继续负责「收养」而非「阻止创建」。
- Q3 结构性冲突: 否。按字面实现不会要求「每文档一个工位」「每次同步都走 IBM」这类反设计；它就是在既有 pr-create 流程内加一层只读检查。
- Q4 门禁失配: 现有门禁测「分支状态 / PR 存在性」；本轮引入「跨 slug 的 raw-key 级 PR 可见性 + commit 祖先归属判定」。维度不同，故**新增检查层**（不改既有 gate 的判据），检查 A 的输出并入既有 recovery 引导来源，保持「判定与引导同源」。

## Input
- 来源：Gitee issue `IL1I5N` / GitHub #5175（raw-20261209T023737Z），severity P2，kind fix。
- 现象：`pr-create-guarded` push 前只按完整分支名分类，不同 slug 分支被视为新分支 → 同一 raw 出现两个不可见 PR；同名分叉时引导只是通用「同步后重试」。

## Problem
raw key 才是稳定身份，slug 是变量。缺少按 raw key 的全状态 PR 可见性检查，导致同一 raw 被多人/多 slug 重复实现而互不可见，只能在 pr-create 阶段事后补救（甚至误用 force 丢弃）。

## Brainstorm

### Option A: 只在 pr-create-guarded（bash）层加检查
- 直接 in-shell 调 `gh`/Gitee API 列 PR + 比较 sha。
- 缺点：bash 里处理多平台/JSON/祖先判定易错、难单测；与 Python handler 重复；跨平台反模式风险高。

### Option B: 在 platform-adapter.guarded_pr_update 内加检查 A/B（Python）
- 复用现有 `handler`（fetch/ensure/远程）+ `pr_lifecycle` 纯函数；检查逻辑放入可单测的纯函数（assess_existing_prs / render_existing_pr_guidance），push 前调用；`pr-create-guarded` 仅透传打印。
- 优点：复用既有 handler 与 classify 语义；纯函数可 RED/GREEN 单测；与 wt-adopt-pr 的 raw-key 判重语义一致；跨平台（GitHub/Gitee）统一。

### Option C: 独立脚本，由 pr-create 调用
- 分离但引入新入口，门禁/审计分散，违背「封装在 pr-create 内」的 issue 要求。

## Decision: Option B
在 `guarded_pr_update` push 之前新增：
1. 从分支提取 raw key；按 key 在双平台查 state=all 的 PR（新增 handler.list_prs + 模块级 find_prs_by_raw_key，判据 head ref 含 `raw-<key>`）。
2. 对每个匹配 PR 用 `git merge-base --is-ancestor <pr_head_sha> <local_head>` 判归属：祖先→「我的」（继续 append）；非祖先→「别人的」（阻塞 + 引导）。纯函数 `assess_existing_prs` 承载判定，`render_existing_pr_guidance` 承载引导（与判定同源）。
3. 平台读取失败 fail-closed 为 unknown/debt，不伪造「无 PR」。
4. diverged 分支复用同一引导（检查 B）。
不放宽任何门禁；不静默 force push；不自动关闭他人 PR。

## Candidate
- candidate_id: C-20261209T023737Z-A
- status: promoted
- milestone: M-20261209T023737Z-A
