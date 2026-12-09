---
schema_version: '1'
local_id: raw-20261209T035444Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261209T035444Z-A
platform_ids:
  github:
    issue_id: '5179'
    url: https://github.com/chatterzhao/freely/issues/5179
    synced_at: ''
primary_platform: github
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-09T03:54:44Z'
updated_at: '2026-12-09T11:35:49Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261209T035444Z-A
source_candidate: ''
completed_at: '2026-12-09T11:35:00Z'
closeout_note: ''
severity: P2
---

# fix: availability-manager 工具切换模型与 ACP 真源脱节

## 背景
`freely-ai-cli-availability-manager` 是 runtime/toolchain 的 availability 子模块，负责 AI CLI 账号可用性/切号/限流/会话恢复。它的正文与 references 仍按旧「每个工具各自用原生 CLI 环境变量切号」模型书写，与已收敛的 ACP 真源脱节。

## 现状（已核实的漂移）
旧话术残留点：
- SKILL.md 核心流程/会话恢复：`codex fork` / `codex resume --last` / `iflow -c` / `iflow -r` / 注入 `CODEX_HOME`、`IFLOW_apiKey`
- SKILL.md 输入面：`tool`: AI CLI 工具名称（codex/iflow/kiro）
- references 下的 `tool-config-matrix.md`、`process-lifecycle.md`、`auth-setup.md` 同步沿用 `CODEX_HOME` / `IFLOW_*` / `iflow -c/-r` 切号语义

真源（`docs/system/workspace/tools.md` + `tools/tool-registry.toml` + runtime）已迁到 ACP：
- 四个 family：claude（claude-agent-acp）、codex（codex-acp）、opencode（opencode acp）、cline
- `cc`/`cc-use-codex-cli`/`kiro-cli`/`iflow`/`claude-code` 都是 claude family 的 registry alias，不是独立切号面
- runtime session/fork/resume 来自 ACP（claude-agent-acp / codex-acp），明确「Freely does not use iflow/kiro tool-native CLI resume semantics as canonical」
- 账号可用性真相是 agent-table 的 `AGENT_AI_TOOL` + slot-first recovery + `AI_FALLBACK_TOOLS` cross-tool fallback，不是「手工 SIGTERM → 换 env → fork」

## 期望
- 在 B1 收敛「ACP 时代 availability-manager 的正确模型」：工具族/slot/alias 如何切号、会话如何经 ACP fork/resume、限流如何触发 slot-first 与 cross-tool fallback。
- 收敛后回写该 skill 正文与相关 references，使其与 tools.md/tool-registry.toml/runtime 一致。

## 验收
- skill 正文不再出现 `IFLOW_apiKey`/`iflow -c/-r`/`codex fork`/`resume --last`/`tool: codex/iflow/kiro` 这类过时话术（除非作为显式 legacy 标注）。
- 与 tools.md「Runtime Adapter Note」「Runtime Availability Note」语义一致，无相互矛盾表述。

## 处理路径
涉及工具切换/会话恢复的逻辑语义，不可 doc-only 硬改；需走 B1 → B2 →（若动实现则 dev/test）→ PR 门禁。

> **Freely 治理**：这是 raw issue `raw-20261209T035444Z`。实现前请用 `wt-create --raw-key 20261209T035444Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
