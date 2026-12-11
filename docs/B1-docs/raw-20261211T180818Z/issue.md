---
schema_version: '1'
local_id: raw-20261211T180818Z
kind: raw
phase_state: dropped
absorbed_into: ''
platform_ids:
  gitee:
    issue_id: IL2986
    url: https://gitee.com/zhaoquan/freely/issues/IL2986
    synced_at: ''
  github:
    issue_id: '5491'
    url: https://github.com/chatterzhao/freely/issues/5491
    synced_at: '2026-12-11T18:17:41Z'
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-11T18:08:18Z'
updated_at: '2026-12-11T18:21:21Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children: []
source_candidate: ''
completed_at: '2026-12-11T18:19:00Z'
closeout_note: 前提被推翻：并发完成竞态，非 scan 缺陷；见 brainstorms.md
severity: P2
---

# fix: scan 把本地已 absorbed/dropped 的 raw 仍列为 ready B1_proposed

## 根因
task-lifecycle-scan 的 file_scan 未把本地 docs/B1-docs/raw-*/issue.md 的终态 phase_state（absorbed/dropped/completed）计入 ready 判定；平台副本可能已关闭或仍 open，但本地已物化终态的 raw 仍以 B1_proposed + ready=true 出现在 scan JSON 中。
## 影响
自主 agent 按 scan 领取任务时，连续遇到 wt-create 拒绝（'raw 已是 absorbed/dropped'）；每次拒绝还会先写 doing 标签再回滚，产生无谓的平台写入与 token 浪费。本会话连续遇到 3 例（20261210T082432Z/082641Z 等）。
## 修复方案
file_scan 读取本地 issue.md 的 phase_state，终态（absorbed/dropped/completed 且有 completed_at）的 raw 不进入 ready B1_proposed 池；若平台副本仍 open，归到 platform_close 或 收口 工位，而不是 B1_proposed。

> **Freely 治理**：这是 raw issue `raw-20261211T180818Z`。实现前请用 `wt-create --raw-key 20261211T180818Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
