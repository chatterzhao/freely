---
schema_version: '1'
local_id: raw-20261211T163835Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261211T163835Z-A
platform_ids:
  gitee:
    issue_id: IL2956
    url: https://gitee.com/zhaoquan/freely/issues/IL2956
    synced_at: ''
  github:
    issue_id: '5502'
    url: https://github.com/chatterzhao/freely/issues/5502
    synced_at: '2026-12-12T04:29:38Z'
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-11T16:38:36Z'
updated_at: '2026-12-12T04:37:29Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children: []
source_candidate: ''
completed_at: '2026-12-12T04:32:00Z'
closeout_note: ''
severity: P2
---

# fix: 本地 scan 记录被每次 scan 覆盖，手工 doing 标签无稳定落点

## 现象
按 dogfood 规则，wt-create 遇到他人占用任务时"不重新 scan，检查本地 scan 记录，有则打 doing 标签，后续选任务排除带 doing 标签的条目"。实际执行发现 `.freely/run/manager-task-source-scan-latest.json` 是每次 `task-source-scan` 整体覆盖的快照，没有官方的 doing 标记字段，也没有对应的 CLI 写入口。

## 后果
- agent 只能自行在 JSON item 上加非标准字段，下一次 scan 即丢失；
- 多沙箱之间无法共享"我看到这个任务被占"的事实；
- doing 标签的时间（判断"超过 1 小时"的唯一依据）没有稳定记录位置。

## 诉求
1. 由 freely 提供 `freely doing mark/unmark <raw-key> --source scan-local` 或等价入口，写入独立状态文件（如 `.freely/state/doing-local.json`），含 `raw_key / marked_at / holder / reason`。
2. scan 输出合并本地 doing 标记（只读合并，不覆盖）；选任务默认排除带标记条目。
3. 支持按 marked_at 判断"超过 1 小时可询问抢单"。
4. 本 issue 只登记设计缺口；实现走独立 B1→B2→dev→PR。

> **Freely 治理**：这是 raw issue `raw-20261211T163835Z`。实现前请用 `wt-create --raw-key 20261211T163835Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
