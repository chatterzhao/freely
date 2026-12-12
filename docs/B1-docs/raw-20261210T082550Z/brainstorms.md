---
b1_id: B1-20261210T082550Z
phase_state: completed
source_raw: raw-20261210T082550Z
source_url: https://gitee.com/zhaoquan/freely/issues/IL1WIT
produced_candidate: C-20261210T082550Z-A
created_at: 2026-12-11
---

# Brainstorms — raw-20261210T082550Z

> 结论：**继续**，单一 candidate `C-20261210T082550Z-A`（`cmd_init` 不调用 `sync_project_tooling_from_source`，致新项目缺 bin/scripts/agents）。

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉

关键词族表（搜 `docs/`、`bin/`、`.freely/`）：

| 关键词族 | 主要命中 |
|---|---|
| 命令 `sync-tooling` / `sync_project_tooling_from_source` | `freely:6273`（函数定义）、`freely:21860`/`:21876`（`cmd_sync_tooling` 唯一调用方）、`docs/system/workspace/commands.md`、`AGENTS.md`「sync-tooling」 |
| 命令 `init` / `cmd_init` / `bootstrap` | `freely:21310`（`cmd_init`）、`freely:21815`（`log_info "init complete"`）、`docs/B2-docs/runtime/selfhost-init/**` |
| 机制 `tool dirs` / `agent_working` / `bin scripts agents` | `sync_project_tooling_from_source:6280-6324`（复制 bin/scripts/agents + agent-roles）、`AGENTS.md`「能力目录」 |
| 门禁 `check-runtime-size` / `.size-budget` | `bin/check-runtime-size`（注释「the file may only get smaller」）、`docs/system/workspace/scripts/runtime/.size-budget`（27166） |
| 相关 raw key | `raw-20261208T160811Z`（父，已 absorbed 为 `I-20261208T160811Z-A`）、`raw-20261208T154228Z`（agent-roles 同步） |

怀疑多份文档：是。skill 部署/工具目录同步同时出现在「实现函数」「cmd 入口」「父 issue PRD」三处，只读一处会误判。

三类分层表：

- 当前生效实现：`freely:6273 sync_project_tooling_from_source`（复制 config + bin/scripts/agents + agent-roles + agent-table 绑定）。权重：现状。
- 历史局部文档：`docs/B2-docs/runtime/selfhost-init/**`（父 `I-20261208T160811Z-A` 的 PRD/pre-tests）。权重：作为设计意图背景，不作为当前真相。
- 当前权威恢复点：`bin/check-runtime-size` + `docs/system/workspace/scripts/runtime/.size-budget`（freely 只许变小）。权重：约束。

矛盾清单：`cmd_init`（`freely:21310`）声称「初始化项目」并在 `:21815` 打印 `init complete`，但从头到尾不调用 `sync_project_tooling_from_source`；同一能力在 `cmd_sync_tooling`（`freely:21876`）是唯一调用方。新项目 init 后 `doctor` 恒 fail-closed，却仍报 complete——「初始化完成」的语义与「缺 tooling 目录」的事实冲突。

二元决策：**继续**。证据：`cmd_sync_tooling`（`:21876`）已正确调用该函数；父 `I-20261208T160811Z-A` PRD 写「tooling sync 增补 bin/scripts/agents 三目录，self-host 跳过」；`cmd_init` 未消费该能力是明确缺口。无覆盖者（平台 open issue 中仅 `IL1WIT` 直接命中 init tooling sync）。

### 外部锚点（引用原文，至少两类）

- 设计文档：`docs/system/workspace/commands.md`「`freely sync-tooling`」（tooling 同步入口）；`AGENTS.md`「能力目录：`bin/`、`docs/system/`、`docs/project-docs/`、`src/`」——工具目录是 freely 能力本体，新项目必须能取得。
- 既有实现注释：`sync_project_tooling_from_source:6279`「raw-20261208T160811Z: a fresh project needs the runtime tool dirs. Identity resolution imports agent_working from the project-local scripts tree; without these dirs doctor always fail-closes.」——能力本身已落地，且注释明确了「新项目需要 tooling 目录」这一意图。
- 门禁源码注释：`bin/check-runtime-size`「the file may only get smaller」+「extract a subcommand into bin/<cmd>; do not raise the budget」。

### 判定（五选一，附证据）

**实现未完成**。能力 `sync_project_tooling_from_source`（`:6273`）已实现并被 `cmd_sync_tooling`（`:21876`）调用；`cmd_init`（`:21310`）从不调用，属于消费缺失，不是设计错误。修法：补调用，不改设计。

### 与既有断言的冲突

无。父 `I-20261208T160811Z-A` 的设计意图即「init 增补 bin/scripts/agents」；本轮是其未完成部分的收尾，不推翻任何既有断言。

### 影响面

- `docs/system/workspace/scripts/runtime/freely`：`cmd_init` 增加一次对 `sync_project_tooling_from_source` 的调用（约 2 行）。
- 上行约束：`freely` 现 27434 行 > 预算 27166，`bin/check-runtime-size` fail-closed「只许变小」。本轮必须净减行（把 `sync_project_tooling_from_source` 抽取到 `scripts/runtime/lib/` 等 sourced 文件），不得抬高预算。

## 0.1 全局适配反思（四问）

- Q1 类别：流程能力（bootstrap/init 的生命周期）。
- Q2 职责边界：与 `cmd_sync_tooling`（CLI 路径）共享「tooling 目录同步」；唯一拥有者应是 `sync_project_tooling_from_source` 这一个函数。init 复用而非重写。
- Q3 结构性冲突：无。两个调用方复用同一函数不产生「每文档一工位」类反设计。
- Q4 门禁失配：是（行数门禁）。`bin/check-runtime-size` 只许 `freely` 变小，而本轮要加调用行；必须用「抽取补偿」实现，不绕过门禁、不抬高预算。

## Input

- raw issue `raw-20261210T082550Z`，gitee IL1WIT / github #5261，severity P0。
- 现场：`freely init`（外部项目）后 `bin/`、`docs/system/workspace/scripts/`、`docs/system/workspace/agents/` 均缺失；`doctor` fail-closed。

## Problem

`cmd_init`（`freely:21310`）初始化新项目时只写 config.toml、自动填路径、探测平台、起 db/a2a，最终 `:21815` 打印 `init complete`，但从不调用 `sync_project_tooling_from_source`（`freely:6273`）。该函数是唯一复制 `bin`、`docs/system/workspace/scripts`、`docs/system/workspace/agents`（+ agent-roles + agent-table 绑定）的路径，其现唯一调用方是 `cmd_sync_tooling`（`freely:21876`）。结果：任何新项目 init 后仍缺工具目录，agent_working 被从项目内 scripts 树 import，缺目录即 doctor/启动恒 fail-closed。

## Brainstorm

### Option A（采用）：init 复用 sync + 抽取补偿行数

- 在 `cmd_init` 末尾（`init complete` 之前）调用 `sync_project_tooling_from_source "$SELF_ROOT" "$project"`（`$SELF_ROOT` 为 freely 安装根，装有权威 bin/scripts/agents）。
- self-host（`$SELF_ROOT == $project`）沿用函数内既有 `_src_root != _dst_root` 的 skip 语义，且对 config 复制增加 self-host 保护。
- 为满足 `bin/check-runtime-size`「只许变小」，把 `sync_project_tooling_from_source` 整体抽取到 `docs/system/workspace/scripts/runtime/lib/tooling-sync.sh`（或等效 sourced 文件），`cmd_init` 与 `cmd_sync_tooling` 都 source 后复用；`freely` 净减约 148 行，抵消新增调用。
- 优点：修 bug 且顺带瘦身 monolith；零新真源；同步逻辑单一。
- 缺点：一次抽取（需保证函数依赖的 helper 仍在 monolith 中可见——source 进同一 shell 上下文即可）。

### Option B（否决）：只加调用不抽取

- 违反 `bin/check-runtime-size`「may only get smaller」，门禁 fail-closed 直接拦截。

### Option C（否决）：不改 init，靠用户手动 `freely sync-tooling`

- 不解决「init 后即缺 tooling」的 bug，仅在外部补一道人工步骤，效率问题原样保留。

## Decision: Option A

理由：单函数复用，顺带满足行数门禁；与父 issue 设计意图一致；不新增真源、不绕门禁。

## Candidate

- candidate_id: C-20261210T082550Z-A
- status: promoted
- milestone: M-20261210T082550Z-A