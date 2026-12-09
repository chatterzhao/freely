---
schema_version: '1'
local_id: raw-20261209T032431Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261209T032431Z-A
platform_ids:
  github:
    issue_id: '5177'
    url: https://github.com/chatterzhao/freely/issues/5177
    synced_at: ''
primary_platform: github
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-09T03:24:31Z'
updated_at: '2026-12-09T10:49:27Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261209T032431Z-A
source_candidate: ''
completed_at: '2026-12-09T10:45:00Z'
closeout_note: ''
severity: P2
---

# docs: CONSTITUTION §7 AI 工具清单与 ACP 能力真源脱节

## 背景
Freely 能力真源已从「`tool:model:mode` + 固定工具清单」迁移到 ACP family 架构（`tools/tool-registry.toml` + `AGENT_AI_TOOL` / adapter policy），但 `CONSTITUTION §7`「AI 执行模式」仍是旧话术，宪法（硬约束）与能力真源脱节。

## 发现
`CONSTITUTION §7` 现状：
- AI 规格格式 `tool:model:mode`，mode=auto|step
- 支持工具：codex / kiro-cli / iflow

实际 capability 真源（`docs/system/workspace/tools.md` + `tools/tool-registry.toml`）：
- canonical ACP family：claude（claude-agent-acp）/ codex（codex-acp）/ opencode（opencode acp）；cc / kiro-cli / iflow 已降为 registry alias
- 运行真相是 `.freely/agent-table.toml` 的 `AGENT_AI_TOOL`；`AI_TOOL` 已移除、由 load_config 自动派生
- mode 已拆成 `AI_MODE`(auto/step) 与 `task_mode`(auto/wait/listen) 两个独立轴

## 期望
- 在 B1 收敛：`CONSTITUTION §7` 的「AI 执行模式」应如何表述，才能既不落后于 ACP capability，又不把实现细节塞进宪法（宪法只写 What/Why，细节归 LAWS 与 tools.md）。
- 收敛后回写 CONSTITUTION（必要时同步 LAWS/AGENTS 引用面），形成可追溯决策。

## 验收
- `CONSTITUTION §7` 与 `tool-registry.toml` / `tools.md` 不再词汇冲突。
- 修改留有 B1 candidate 决策记录（brainstorms/candidates），非裸改宪法。

## 处理路径
涉及宪法（硬约束）措辞，不可 docs-only 硬改；需走 B1 → B2 →（若动实现则 dev/test）→ PR 门禁，不得绕过。

> **Freely 治理**：这是 raw issue `raw-20261209T032431Z`。实现前请用 `wt-create --raw-key 20261209T032431Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
