---
b1_id: B1-20261210T130200Z
phase_state: completed
source_raw: raw-20261210T130200Z
source_url: https://github.com/chatterzhao/freely/issues/5338
produced_candidate: C-20261210T130200Z-A
created_at: 2026-12-11
---

# Brainstorms — raw-20261210T130200Z

> 结论：**继续**，单一 candidate `C-20261210T130200Z-A`（deploy-skills 的 tool_dir 硬编码映射不识别 hwdevspace/cline，且忽略 ACP overlay 的 `[<tool>.skill] dir` 声明）。

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉

关键词族表（搜 `docs/`、`bin/`、`.freely/`）：

| 关键词族 | 主要命中 |
|---|---|
| 命令 `deploy-skills` | `docs/system/workspace/scripts/skills/deploy-skills`、`docs/system/workspace/commands.md:17,280`、`bin/deploy-skills` |
| 机制 `tool_dir` / `unsupported tools` | `deploy-skills:107-127`（硬编码 case）、`:248`（WARNING unsupported tools） |
| 配置 `[*.skill] dir` | `.freely/acp-tool-config.toml:72-73`（`[hwdevspace.skill] dir="${HOME}/.hwcloud/skills"`） |
| ACP 工具名 | `docs/system/workspace/skills/freely-ai-cli-availability-manager/SKILL.md:104`（ACP 工具族/alias）、`docs/system/workspace/scripts/skills/tool-registry.toml` |
| 相关 raw key | `raw-20261210T135832Z`（--json banner）、`raw-20261210T135902Z`（scaffold banner）、`raw-20261211T071250Z`（package allowlist） |

怀疑多份文档：是。skill 部署目录同时出现在「部署脚本硬编码映射」「ACP overlay 配置」「手工 workaround 文档」三处。不能只读硬编码映射就下结论。

三类分层表：

- 当前生效实现：`docs/system/workspace/scripts/skills/deploy-skills:107-127` 的 `tool_dir()` 仅覆盖 claude*/codex*/oc-*/opencode*/cc*，其余返回空。权重：现状。
- 历史局部文档：`FREELY_DOGFOOD_STATUS.md` 中 `cp -r docs/system/workspace/skills/* ~/.hwcloud/skills/` 的 workaround。权重：仅背景。
- 当前权威恢复点：`.freely/acp-tool-config.toml:72-73` 的 `[hwdevspace.skill] dir` 声明 + `docs/system/workspace/commands.md:280` 的 deploy-skills 语法。权重：判定依据。

矛盾清单：deploy-skills 声称「部署 workspace skills 到 AI 工具目录」（commands.md:17），但 ACP overlay 已声明 hwdevspace 的 skill 目录，脚本却不读取该配置、将其判为 unsupported。配置与实现不一致。

平台 open issue 广搜（`platform-adapter.py search-all deploy-skills hwdevspace skill dir`）：

| platform | issue_id | 可证伪断言 | 验证结果 | 治理动作 |
|---|---|---|---|---|
| github | 5338 | deploy-skills 跳过 hwdevspace，技能未部署到 ~/.hwcloud/skills | 支持（`tool_dir:107-127` 无 hwdevspace case + 实测 WARNING） | 本 raw 为唯一 owner，继续 |
| gitee | IL1YJO（raw-20261210T113304Z） | harness-status 忽略项目级 acp-tool-config 覆盖 | 未决（harness 维度，同类配置覆盖问题） | 部分覆盖：保留各自 issue；本 raw 只修 deploy-skills 的 skill dir 读取 |
| gitee | IL1ZCR（raw-20261210T135902Z） | scaffold banner 污染 | 无关 | 不动作 |

二元决策：**继续**。证据：github #5338 / gitee IL1Z4I；`deploy-skills:107-127` 与 `.freely/acp-tool-config.toml:72-73` 的对照。

### 外部锚点（引用原文，至少两类）

- 公开契约：`docs/system/workspace/commands.md:17`「`freely deploy-skills` | 部署 workspace skills 到 AI 工具目录」。
- 当前实现：`deploy-skills:107`「`# Map tool name to skill directory`」+ `:125`「`*) echo "" ;;`」——未知工具返回空。
- 配置声明：`.freely/acp-tool-config.toml:72`「`[hwdevspace.skill]`」、`:73`「`dir = "${HOME}/.hwcloud/skills"`」。
- 失败证据：`deploy-skills:248`「`echo "WARNING: unsupported tools:$unknown_tools" >&2`」。
- raw issue：`raw-20261210T130200Z/issue.md` 期望「deploy-skills 应识别 ACP overlay 声明的 skill 目录」。

### 判定（五选一）

- **bug**：能力存在（部署脚本可写任意目录），配置已声明目标目录，但工具名→目录映射层未读取配置，导致能力对 hwdevspace 不可用。

### 与既有断言的冲突

- 无。新增配置驱动的目录解析不删除任何既有映射；claude/codex/opencode 的硬编码映射保留为回退。

### 影响面

- `docs/system/workspace/scripts/skills/deploy-skills`：在 `tool_dir()` 中优先读取 ACP overlay `[<tool>.skill] dir`（展开 `${HOME}`），回退到既有硬编码映射。
- 新增 RED 测试：断言配置声明的目录被识别，且未知工具仍保持 unsupported。

## 0.1 全局适配反思（四问）

- Q1 类别：流程能力（skill 部署工具目录解析）。
- Q2 职责边界：与 `acp-tool-config.toml` 共享「工具能力声明」职责；配置是权威，deploy-skills 是消费者。本变更只让消费者读配置。
- Q3 结构性冲突：无反设计。不要求每个工具新增硬编码 case；配置驱动反而消除重复。
- Q4 门禁失配：现有测试可能只覆盖 claude 等硬编码工具；本轮新增「配置覆盖优先」维度，互补而非放宽。

## Input

- raw issue `raw-20261210T130200Z`，github #5338 / gitee IL1Z4I，severity P2。
- 现场证据：`freely deploy-skills` 输出 `WARNING: unsupported tools: hwdevspace`，技能未进入 `~/.hwcloud/skills`，需手工 cp workaround。

## Problem

`deploy-skills` 的 `tool_dir()` 用硬编码 case 映射工具名到 skill 目录，只认识 claude/codex/opencode/cc 等。项目级 ACP overlay `.freely/acp-tool-config.toml` 已用 `[hwdevspace.skill] dir` 声明目标目录，但脚本不读取该配置，把 hwdevspace（及 cline）判为 unsupported 并跳过部署。以 hwdevspace ACP 作为 manager/worker/reviewer 执行层时，freely 工作流技能无法加载，自举受阻。

## Brainstorm

### Option A（采用）：配置优先 + 硬编码回退

- 在 `tool_dir()` 中先用 python3 tomllib 读取 `.freely/acp-tool-config.toml`，查 `[<tool>.skill] dir`；命中则展开 `${HOME}` 并返回。
- 未命中时回退到现有 case 映射；仍无映射则返回空（保持 unsupported 行为）。
- 优点：配置是真源，新增 ACP 工具无需改脚本；向后兼容。
- 缺点：引入一次 python3 调用（项目已有 tomllib 依赖，无害）。

### Option B（否决）：为 hwdevspace/cline 各加硬编码 case

- 优点：零配置读取。
- 缺点：每新增 ACP 工具都要改脚本，与 overlay 配置重复；配置里的 dir 改动不会生效，真源分裂。

### Option C（否决）：改工具注册表统一声明 skill dir

- 缺点：tool-registry.toml 与 acp-tool-config.toml 两个真源，改动面更大，超出本 raw 边界。

## Decision: Option A

理由：配置已是能力的权威声明，让消费者读取它可消除「配置有、实现不认」的偏差，并为未来 ACP 工具提供通用路径；硬编码映射保留为回退，零回归。

## Candidate

- candidate_id: C-20261210T130200Z-A
- status: promoted
- milestone: M-20261210T130200Z-A
