---
schema_version: '1'
local_id: raw-20261210T125009Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261210T125009Z-A
platform_ids:
  gitee:
    issue_id: IL1Z2T
    url: https://gitee.com/zhaoquan/freely/issues/IL1Z2T
    synced_at: ''
  github:
    issue_id: '5336'
    url: https://github.com/chatterzhao/freely/issues/5336
    synced_at: ''
primary_platform: gitee
canonical_issue_path: docs/B2-docs/runtime/pr-merge-gate/raw-20261210T125009Z/issues/I-20261210T125009Z-A.md
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-10T12:50:09Z'
updated_at: '2026-12-10T21:53:12+08:00'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: open
promoted_children:
- I-20261210T125009Z-A
source_candidate: docs/B1-docs/raw-20261210T125009Z/candidates.md#C-20261210T125009Z-A
completed_at: '2026-12-10T22:10:00Z'
closeout_note: ''
severity: P2
---

# fix: pr-merge-guarded PR gate ignores non-GitHub (Gitee) PRs

## 现象
`freely pr-merge-guarded develop <branch>` 在 develop 分支执行时，即使 PR 已在主平台 Gitee 创建且状态正常，仍报 `[MERGE-GUARD] no open PR found.` 并 exit 1。只有仓库额外配置 github remote、且 GitHub 上也存在同名 PR 时才能通过。

## 复现
1. 仓库 remote 仅 `origin=https://gitee.com/zhaoquan/freely.git`（典型的国内/Gitee 首选项目）。
2. 走完 `freely feedback → wt-create → ... → pr-create-guarded`，Gitee PR 成功创建（如 #326）。
3. `freely pr-merge-guarded develop <fix-branch>` → PR gate 失败：`no open PR found`。
4. 添加 github remote 并用 `pr-create-guarded` 同步创建 GitHub PR 后，同一命令通过。

## 根因
`docs/system/workspace/scripts/worktree/pr-merge-guarded:914-922` 的 PR gate 只调用 `gh pr list --head <branch> --state OPEN`，完全不查询 Gitee PR。当项目以 Gitee 为主平台（或未配置 github remote）时，合法的 Gitee PR 被当作“无 PR”，合并被误拦。

## 影响
Gitee-first 项目必须额外配置 github remote 并创建重复 PR 才能合并，违反“主仓权威/单平台即可走完整生命周期”的设计；无 GitHub 账号的用户被硬阻塞。

## 期望
PR gate 应按 `FREELY_PRIMARY_PLATFORM` / 已配置平台查询对应平台的 open PR（复用 platform-adapter 的 PR 查询能力），GitHub 不再是唯一判据；至少在 gitee 为 primary 时，Gitee open PR 即满足 gate。补充 RED 测试覆盖仅 gitee 场景。

> **Freely 治理**：这是 raw issue `raw-20261210T125009Z`。实现前请用 `wt-create --raw-key 20261210T125009Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
