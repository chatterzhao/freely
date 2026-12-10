---
schema_version: '1'
local_id: raw-20261210T124316Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261210T124316Z-A
platform_ids:
  gitee:
    issue_id: IL1Z0W
    url: https://gitee.com/zhaoquan/freely/issues/IL1Z0W
    synced_at: ''
  github:
    issue_id: '5335'
    url: https://github.com/chatterzhao/freely/issues/5335
    synced_at: ''
primary_platform: gitee
canonical_issue_path: docs/B2-docs/runtime/scan/raw-20261210T124316Z/issues/I-20261210T124316Z-A.md
last_synced_comment_at:
  github: '2026-12-10T13:58:50Z'
  gitee: '2026-12-10T13:58:50Z'
hash: ''
created_at: '2026-12-10T12:43:16Z'
updated_at: '2026-12-10T14:03:40Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261210T124316Z-A
source_candidate: ''
completed_at: '2026-12-10T13:58:49Z'
closeout_note: ''
severity: P2
---

# fix: task-source-scan lists prunable ghost worktrees as ready tasks

## 现象

项目从 /workspace/freely 迁移到 codespace 后，git worktree 注册表里残留 6 个指向 /workspace/freely-worktrees/... 的 prunable 条目（目录已不存在）。freely task-source-scan 把这些幽灵工位列为 station=收口、ready=true 的待办，next_action 要求 Manager 去不存在的目录执行 B1。

## 影响

- Manager 会按 scan 输出派工到不存在的工位，浪费调度并产生无效 wt-create。
- 迁移/恢复项目后旧工位残留会长期污染 scan ready 队列。

## 期望

scan 应先 prune 失效 worktree 注册（或把 prunable 判为不可执行），不把 git 标记为 prunable 的工位列为 ready 任务。

## 验收

- 含 prunable 注册的项目执行 task-source-scan，ready 批次不再包含这些 key。
- 新增测试覆盖 prunable worktree 被过滤。

## 关联

本问题在 raw-20261210T120211Z 的 B1 预研中识别但因边界独立未合并处理。

> **Freely 治理**：这是 raw issue `raw-20261210T124316Z`。实现前请用 `wt-create --raw-key 20261210T124316Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

### comment-20261210T135849Z
- source: system
- event: promote_finalized
- children: ["I-20261210T124316Z-A"]

拆解为以下任务:
1. [I-20261210T124316Z-A](will-be-updated)
