---
schema_version: '1'
local_id: raw-20261211T072539Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261211T072539Z-A
platform_ids:
  github:
    issue_id: '5387'
    url: https://github.com/chatterzhao/freely/issues/5387
    synced_at: ''
  gitee:
    issue_id: IL250I
    url: https://gitee.com/zhaoquan/freely/issues/IL250I
    synced_at: ''
primary_platform: github
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-11T07:25:39Z'
updated_at: '2026-12-11T07:26:29Z'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: open
promoted_children:
  - I-20261211T072539Z-A
source_candidate: docs/B1-docs/raw-20261211T072539Z/candidates.md#C-20261211T072539Z-A
completed_at: '2026-12-11T07:45:00Z'
closeout_note: ''
severity: P2
---

# fix: pr-review-guarded 迁移后 reviewer 身份解析 fail-closed

## 现象
在 fix/raw-* worktree 中执行 freely pr-review-guarded 时失败：
ERROR: cannot resolve reviewer identity from agent_working or agent-table for branch <branch> (fail-closed)

## 根因
1. .freely/config.toml 中 FREELY_HOME = /workspace/codespace/freely 是旧绝对路径；项目迁移到新路径后失效。
2. wt-create seed 只复制 tool-boundary-bootstrap.md 并 link agent-table.toml（link 指向旧路径），worktree 中缺少有效 .freely/agent-table.toml。
3. pr-review-guarded 先查 worktree 的 agent-table manager（缺失），fallback 读 config.toml 的 FREELY_HOME 找 manager，因路径失效找不到，最终 fail-closed。

## 影响
迁移过路径的项目，worktree 的 PR review 全部无法通过，阻塞整个 guarded PR lifecycle（review 失败会关闭 PR，pr-merge 的 PR gate 随即报 no open PR）。

## 期望
1. FREELY_HOME 应相对项目根动态解析，或由 relocation doctor 在路径迁移后自动修复。
2. wt-create seed 应在 worktree 放置可用 agent-table.toml 副本，而非指向旧绝对路径的 link。
3. pr-review-guarded 解析 manager 时，FREELY_HOME 失效应 fallback 到当前 PROJECT_ROOT 的 agent-table.toml。

## 复现
迁移 freely 到新路径（保留 .git 与 worktree）→ 在 fix worktree 执行 freely pr-review-guarded <branch> → reviewer identity fail-closed。

## 临时绕过（已验证）
手工 cp 主仓 .freely/agent-table.toml 到 worktree 后 pr-review 身份解析通过。

> **Freely 治理**：这是 raw issue `raw-20261211T072539Z`。实现前请用 `wt-create --raw-key 20261211T072539Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
