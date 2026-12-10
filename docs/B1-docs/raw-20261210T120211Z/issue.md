---
schema_version: '1'
local_id: raw-20261210T120211Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261210T120211Z-A
platform_ids:
  gitee:
    issue_id: IL1YS8
    url: https://gitee.com/zhaoquan/freely/issues/IL1YS8
    synced_at: ''
  github:
    issue_id: '5318'
    url: https://github.com/chatterzhao/freely/issues/5318
    synced_at: ''
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-10T12:02:11Z'
updated_at: '2026-12-10T20:02:50+08:00'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: open
promoted_children:
- I-20261210T120211Z-A
source_candidate: ''
completed_at: '2026-12-10T12:30:00Z'
closeout_note: ''
severity: P2
---

# fix: stale PROJECT_ROOT after relocation hard-fails doctor/live-status

## 现象

项目从 /workspace/freely 迁移到 codespace 目录后，.freely/config.toml 仍保留 PROJECT_ROOT="/workspace/freely"。此时 freely doctor / freely live-status 全部报 PROJECT_ROOT directory does not exist 并退出，项目本身 git 完整可操作。

## 影响

- 迁移/复制/恢复项目后所有读配置的命令不可用。
- 扫描结果里的 worktree 路径仍指向旧根 /workspace/freely-worktrees/...，产生 prunable 幽灵工位。
- 用户只能手工编辑 config.toml，没有自愈入口。

## 期望

- PROJECT_ROOT 指向的目录不存在时，结合 --project / git 根做受控自愈或给出可执行修复命令，而不是裸失败。
- scan 不把 prunable 幽灵工位列为 ready 任务。

## 验收

- 迁移后在新路径执行 doctor/live-status 不再硬失败。
- 自愈有审计记录，可通过 doctor 看到提示。
- scan ready 批次不含 prunable worktree。

> **Freely 治理**：这是 raw issue `raw-20261210T120211Z`。实现前请用 `wt-create --raw-key 20261210T120211Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
