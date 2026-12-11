---
schema_version: '1'
local_id: raw-20261211T075636Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261211T075636Z-A
platform_ids:
  gitee:
    issue_id: IL25MH
    url: https://gitee.com/zhaoquan/freely/issues/IL25MH
    synced_at: ''
  github:
    issue_id: '5408'
    url: https://github.com/chatterzhao/freely/issues/5408
    synced_at: ''
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-11T07:56:37Z'
updated_at: '2026-12-11T15:57:12+08:00'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: open
promoted_children: []
source_candidate: ''
completed_at: '2026-12-11T08:00:00Z'
closeout_note: ''
severity: P2
---

# fix: develop-push 跳过导致双平台 develop 分叉卡死

## 现象
pr-merge-guarded 合并成功后把 develop 推到 origin(gitee)，但 github/develop 停在旧 commit。再次 wt-create 报 Platform divergence detected 并提示运行 freely develop-push attempt；但该命令因 followthrough_state=clean 直接 attempt_status: skipped，无法修复分叉，只能手工 git push github develop。

## 根因
develop-push attempt 只在有 pending followthrough 状态时推送；它没有覆盖『本地 develop 落后 origin 且两平台 remote refs 不一致』的稳态分叉场景。

## 影响
每次合并后 intake(github) develop 落后 primary(gitee)，下一个任务无法开工位，必须人工裸 git push 绕开封装命令，破坏 dogfood 闭环。

## 修复方案
develop-push attempt 在 state=clean 时仍先对比 github/develop 与 origin/develop：若两者不等且互为祖先（纯快进关系），自动以较新者为准快进本地并推送到落后平台；仅在不互为祖先（真分叉）时才拒绝并给合并指引。补回归测试覆盖 clean+platform-behind 场景。

> **Freely 治理**：这是 raw issue `raw-20261211T075636Z`。实现前请用 `wt-create --raw-key 20261211T075636Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
