---
b1_id: B1-20261210T135849Z
phase_state: completed
source_raw: raw-20261210T135849Z
source_url: https://github.com/chatterzhao/freely/issues/5358
produced_candidate: C-20261210T135849Z-A
created_at: 2026-12-11
---

# Brainstorms — raw-20261210T135849Z

> 结论：**继续**，单一 candidate `C-20261210T135849Z-A`（pr-create-guarded 帮助声明 flag 接口，实现却读位置参数；统一为 flags + 位置参数向后兼容）。

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉

关键词族表（搜 `docs/`、`bin/`、`.freely/`）：

| 关键词族 | 主要命中 |
|---|---|
| 命令名 `pr-create-guarded` | `docs/system/workspace/scripts/worktree/pr-create-guarded`、`docs/system/workspace/commands.md:120`、`bin/freely`（usage 行）、`docs/system/workspace/skills/freely-workflow-guarded-execution/SKILL.md` |
| 参数名 `--title/--body/--base` | `docs/system/workspace/commands.md:120`「**语法**: `freely pr-create-guarded [--title <title>] [--body <body>] [--base <branch>]`」；`pr-create-guarded:8` 同款 usage 注释 |
| 实现读取 `title="${1:-}"` | `pr-create-guarded:28-30`（位置参数读取）、`:560`（`guarded-pr-update ... "$title" "$body"`) |
| 门禁参数 `--base` | `pr-create-guarded:69,150,231`（phase_gate / fetch / governance-merge-gate 都使用 `$base`） |
| 相关 raw key | `raw-20261211T010338Z`（guarded 命令忽略平台角色，与参数解析正交）、`raw-20261210T135902Z`（CLI banner 污染 stdout）、`raw-20261210T135832Z`（--json banner） |

怀疑多份文档：是。同一命令的接口同时出现在「帮助真源」（`commands.md`、`bin/freely` usage、脚本头注释）、「实现真源」（`worktree/pr-create-guarded`）与「历史 raw 文档」（`docs/B1-docs/raw-*`）。不能只读帮助就下结论。

三类分层表：

- 当前生效实现：`docs/system/workspace/scripts/worktree/pr-create-guarded:28-30`（位置参数）、`:560`（把 title/body 交给平台 adapter）。权重：现状。
- 历史局部文档：`docs/B1-docs/raw-20261210T135832Z/`、`raw-20261210T135902Z`（同为 CLI 输出层问题，但根因不同）。权重：仅背景。
- 当前权威恢复点：`docs/system/workspace/commands.md:120`（公开契约）、`pr-create-guarded:8`（脚本自述）、`raw-20261210T135849Z/issue.md`（复现与期望）。权重：判定依据。

矛盾清单：`commands.md:120` 与脚本头 `pr-create-guarded:8` 都声明 `[--title <title>] [--body <body>] [--base <branch>]`，而 `:28-30` 用 `title="${1:-}"; body="${2:-}"; base="${3:-develop}"` 把第一个 flag 当位置参数。这是**帮助契约与实现不一致**，不是两份历史文档冲突——公开契约与脚本自述一致，只有实现偏离。

平台 open issue 广搜（`platform-adapter.py search-all pr-create-guarded title body`）：

| platform | issue_id | 可证伪断言 | 验证结果 | 治理动作 |
|---|---|---|---|---|
| github | 5358 | 帮助声明 flags，实现只读位置参数 → 按帮助调用失败 | 支持（`commands.md:120` vs `pr-create-guarded:28-30` 逐行比对） | 本 raw 为唯一 owner，继续 |
| gitee | IL207H（raw-20261211T010338Z） | guarded 命令忽略已配置平台角色 | 未决（角色解析维度，与参数解析正交） | 部分覆盖：保留各自 issue；本 raw 只修参数解析，不碰角色解析 |
| gitee | IL1ZCO（raw-20261210T135832Z） | --json banner 污染 | 未决（输出层维度，非参数层） | 不动作，属另一 owner |

二元决策：**继续**。证据：github #5358（https://github.com/chatterzhao/freely/issues/5358）、gitee IL1ZCP；`docs/system/workspace/commands.md:120` 与 `docs/system/workspace/scripts/worktree/pr-create-guarded:8,28-30` 的逐行比对。

### 外部锚点（引用原文，至少两类）

- 公开契约：`docs/system/workspace/commands.md:120`「**语法**: `freely pr-create-guarded [--title <title>] [--body <body>] [--base <branch>]`」。
- 脚本自述：`docs/system/workspace/scripts/worktree/pr-create-guarded:8`「`#   freely pr-create-guarded [--title <title>] [--body <body>] [--base <branch>]`」。
- 当前实现：`pr-create-guarded:28`「`title="${1:-}"`」、`:29`「`body="${2:-}"`」、`:30`「`base="${3:-develop}"`」。
- 消费者：`pr-create-guarded:560`「`guarded-pr-update "$current_branch" "$base" "$title" "$body"`」——title/body 是真实下游参数，解析错会传到平台。
- raw issue：`raw-20261210T135849Z/issue.md`「期望：帮助与实现统一：要么实现真正解析 flags，要么修改帮助为位置参数形式并保留向后兼容」。

### 判定（五选一）

- **bug**：公开契约与脚本自述一致（flags），实现偏离（位置参数）。不是设计错误（设计本身自洽），不是能力缺失（脚本已接收 title/body/base 并传给 adapter）。是接口解析层的实现偏差。

### 与既有断言的冲突

- 无。统一为 flags 解析并保留位置参数回退，不削弱任何门禁；`--base` 默认值 `develop` 保持不变。

### 影响面

- `docs/system/workspace/scripts/worktree/pr-create-guarded`：替换 `:28-30` 的位置参数读取为 flag 解析 + 位置参数回退。
- 新增 RED 测试：断言脚本含统一解析标记，且在模拟 flag 调用下 `--body` 不再被当成位置参数。
- 不改 `docs/system/workspace/commands.md`（公开契约本就正确）；不改 platform-adapter。

## 0.1 全局适配反思（四问）

- Q1 类别：流程能力（CLI 接口解析与帮助一致性）。
- Q2 职责边界：与 `commands.md` / `bin/freely` usage 共享「接口声明」职责；公开契约已正确，最终判定归实现。本变更只改实现，不改契约。
- Q3 结构性冲突：无反设计。不要求新增工位或额外 IBM 流程；flags 是声明式接口，不引入第二套语义。
- Q4 门禁失配：`pretests-gate` 测的是文档完备性，本轮新增「接口解析一致性」维度；两者互补，不是放宽门禁。需要真实进程级测试断言 flag 解析。

## Input

- raw issue `raw-20261210T135849Z`，github #5358 / gitee IL1ZCP，severity P2。
- 现场证据：dogfood 中按 `freely --help` 传 `--title "..." --body "..."`，脚本把 `--body` 当成第 2 个位置参数，`phase_gate.py` 报 `argument --base: expected one argument` 而失败。

## Problem

`pr-create-guarded` 的公开帮助与脚本头注释都声明 `[--title <title>] [--body <body>] [--base <branch>]` flag 接口，但实现用 `title="${1:-}"; body="${2:-}"; base="${3:-develop}"` 读位置参数。按帮助调用时，`$1=--title`、`$2=<title>`、`$3=--body`……`body` 被错置，`base` 缺失或错位，导致下游 `phase_gate.py` / `guarded-pr-update` 收到错误参数，PR 创建失败。遵循官方文档的第一步即被误导。

## Brainstorm

### Option A（采用）：实现 flag 解析 + 位置参数回退

- 在 `:28-30` 处用 `while/case` 解析 `--title|--title=|--body|--body=|--base|--base=` 与 `-h|--help`；未知参数与位置参数收集到数组。
- 位置参数按顺序回退填充 title/body/base（保留旧用法）；flags 优先。
- 默认值保持 `title=""`、`body=""`、`base="develop"`。
- 优点：同时满足公开契约与向后兼容；改动集中在一处；RED/GREEN 可精确验证。
- 缺点：解析循环约 20 行，需确认不引入 bash 反模式（跨平台门禁校验）。

### Option B（否决）：只改帮助为位置参数形式

- 优点：零代码改动。
- 缺点：破坏已发布公开契约（`commands.md` 是机器/人共用的语法真源），已有按 flag 调用的脚本全部失效；与本轮 dogfood 期望（帮助正确）相悖。

### Option C（否决）：引入 getopts

- 缺点：bash `getopts` 不支持长选项（`--title`），需额外封装；`pr-create-guarded` 是 bash 脚本且项目既有风格用 case 循环，引入 getopts 徒增复杂度与跨平台风险。

## Decision: Option A

理由：公开契约（`commands.md:120` + 脚本头注释）本就正确，应让实现对齐契约而非降级契约；位置参数回退保证既有调用不回归；`--base` 默认值不变，不改变任何门禁语义。Option B/C 的代价与风险更高。

## Candidate

- candidate_id: C-20261210T135849Z-A
- status: promoted
- milestone: M-20261210T135849Z-A
