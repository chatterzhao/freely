---
schema_version: '1'
local_id: raw-20261208T115840Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261208T115840Z-A
platform_ids:
  github:
    issue_id: '5058'
    url: https://github.com/chatterzhao/freely/issues/5058
    synced_at: ''
  gitee:
    issue_id: IL1ESI
    url: https://gitee.com/zhaoquan/freely/issues/IL1ESI
    synced_at: '2026-12-08T12:02:01Z'
primary_platform: github
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-08T11:58:40Z'
updated_at: '2026-12-08T12:40:30Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261208T115840Z-A
source_candidate: ''
completed_at: '2026-12-08T12:00:00Z'
closeout_note: ''
severity: P2
---

# fix: daemon stop 候选 pid 变量 set -u 安全初始化

## 现象
收养 Gitee IL0YDY：freely daemon stop 在 watchdog 候选 pid 未初始化时触发 'watchdog_candidates: unbound variable' 崩溃（set -u）。

## 根因
stop 路径读取 watchdog 候选 pid 数组前未初始化，set -u 下未定义变量直接退出。

## 期望
stop 路径对候选 pid 变量做安全初始化（:- 默认值/空数组），保证无候选时正常停止；补回归测试。

## 边界
不改变 stop 的进程终止语义，只修 unbound 崩溃。

> **Freely 治理**：这是 raw issue `raw-20261208T115840Z`。实现前请用 `wt-create --raw-key 20261208T115840Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
