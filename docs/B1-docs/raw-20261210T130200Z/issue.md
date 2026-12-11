---
schema_version: '1'
local_id: raw-20261210T130200Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261210T130200Z-A
platform_ids:
  github:
    issue_id: '5338'
    url: https://github.com/chatterzhao/freely/issues/5338
    synced_at: ''
  gitee:
    issue_id: IL1Z4I
    url: https://gitee.com/zhaoquan/freely/issues/IL1Z4I
    synced_at: ''
primary_platform: github
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-10T13:02:00Z'
updated_at: '2026-12-11T07:59:36Z'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: closed
promoted_children: []
source_candidate: ''
completed_at: '2026-12-11T07:25:00Z'
closeout_note: ''
severity: P2
---

# fix: deploy-skills 跳过 hwdevspace 致技能未部署到 ~/.hwcloud/skills

## 现象
以 hwdevspace ACP（`hwcloud serve --acp`）作为 manager/worker/reviewer 执行层时，`.freely/acp-tool-config.toml` 已声明 `[hwdevspace.skill] dir = "${HOME}/.hwcloud/skills"`；但 `freely deploy-skills` 输出 `WARNING: unsupported tools: cline hwdevspace`，33 个 skill 全部落到 ~/.claude/skills 等目录，未部署到 ~/.hwcloud/skills。

## 复现
1. .freely/acp-tool-config.toml 含 [hwdevspace]（binary=hwcloud, args=[serve,--acp]）及 [hwdevspace.skill] dir=${HOME}/.hwcloud/skills。
2. .freely/agent-table.toml 三角色 slot=hwdevspace-apikey-hwdevspace。
3. `freely deploy-skills` → WARNING unsupported tools: cline hwdevspace；`ls ~/.hwcloud/skills` 为空/缺失。

## 根因
docs/system/workspace/scripts/skills/deploy-skills 的 `_skill_dir` 仅 case claude*/codex*/oc-*/opencode*/cc*（约 107-121 行），无 hwdevspace 映射；而 ACP overlay 已声明该工具技能目录，两者不一致。

## 影响
hwdevspace 作为执行 harness 时，freely 工作流 skill（freely-workflow-guarded-execution / doc-B1_IBM / dev-loop / test-execution 等）不会进入 ~/.hwcloud/skills，agent 无法按 AGENTS.md 强制加载，hwdevspace 自举受阻（本次只能手动 cp docs/system/workspace/skills/* ~/.hwcloud/skills 绕过）。

## 期望
deploy-skills 读取工具在 acp-tool-config overlay 中声明的 [<tool>.skill].dir 作为部署目标（单一真源），或原生支持 hwdevspace → ~/.hwcloud/skills，消除静默跳过。

> **Freely 治理**：这是 raw issue `raw-20261210T130200Z`。实现前请用 `wt-create --raw-key 20261210T130200Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
