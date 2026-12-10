---
schema_version: '1'
local_id: raw-20261210T130754Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261210T130754Z-A
platform_ids:
  github:
    issue_id: '5340'
    url: https://github.com/chatterzhao/freely/issues/5340
    synced_at: ''
  gitee:
    issue_id: IL1Z4R
    url: https://gitee.com/zhaoquan/freely/issues/IL1Z4R
    synced_at: ''
primary_platform: github
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-10T13:07:54Z'
updated_at: '2026-12-10T13:46:54Z'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: closed
promoted_children: []
source_candidate: ''
completed_at: '2026-12-10T13:37:00Z'
closeout_note: ''
severity: P1
---

# fix: wt-create 先认领 doing 后遇 develop dirty 失败留悬挂认领

## 现象
全新 `freely init` 后（init 会向 AGENTS.md 追加运行时能力段，使 develop 工作树变 dirty），执行
`freely wt-create --raw-key <key> --source platform --kind fix --slug <slug>`：
1) 先对 github+gitee 认领 doing（两平台打 doing 标签 + 写本地 doing 归属）；
2) 随后才做 develop 同步检查，报 `ERROR: primary develop worktree is dirty; refusing to sync develop` 并中止，**未创建工位**；
3) 但第 1 步的认领未回滚 —— issue 被永久标记为“其他会话认领(doing)”。
再次 wt-create 直接拒绝：`拒绝创建工位: raw-... 已被其他会话/设备认领（doing 标签）`；需人工 release-doing（且默认 not_owner 还要 --human-authorized）才能解。

## 复现
1. 干净仓库 `freely init`（AGENTS.md 被追加→develop dirty）。
2. `freely wt-create --raw-key K --source platform --kind fix --slug s` → 认领成功但 develop dirty 中止。
3. 再跑 `freely wt-create --raw-key K ...` → 报“已被其他会话认领(doing)”。

## 根因
wt-create 的“认领 doing”发生在“develop clean 同步检查”之前，且失败路径没有回滚认领（platform doing 标签 + 本地 doing 记录）。

## 影响
bootstrap 阶段一次失败即让 raw issue 卡死为 doing，其他会话/设备无法认领；叠加 init 让 develop dirty，等于新项目第一步起不来。用户被迫手工 release-doing。

## 期望
- 先校验 develop 干净 / 可同步，再认领 doing；或
- 工位创建失败时自动回滚 platform doing 标签 + 本地 doing 归属（原子化）；release-doing 对自己 session 的残留不应被判 not_owner。

> **Freely 治理**：这是 raw issue `raw-20261210T130754Z`。实现前请用 `wt-create --raw-key 20261210T130754Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
