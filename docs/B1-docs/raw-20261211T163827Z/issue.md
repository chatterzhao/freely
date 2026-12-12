---
schema_version: '1'
local_id: raw-20261211T163827Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261211T163827Z-A
platform_ids:
  gitee:
    issue_id: IL2954
    url: https://gitee.com/zhaoquan/freely/issues/IL2954
    synced_at: ''
  github:
    issue_id: '5501'
    url: https://github.com/chatterzhao/freely/issues/5501
    synced_at: '2026-12-12T04:28:42Z'
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-11T16:38:27Z'
updated_at: '2026-12-12T04:44:41Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children: []
source_candidate: ''
completed_at: '2026-12-12T04:38:00Z'
closeout_note: ''
severity: P2
---

# fix: wt-create doing 认领存在 TOCTOU 竞态，check 与 claim 之间可被其他沙箱抢先

## 现象
dogfood 中先执行 `freely doing-status <key>` 确认无 holder，几秒后同一 key 执行 `freely wt-create`，被拒绝：`platform doing holder(s): gitee, github`。本机多沙箱并行开发，另一沙箱在 check→claim 窗口内完成认领。

## 根因
`docs/system/workspace/scripts/worktree/wt-create` 的 doing 决策链把"只读查状态"与"写认领"拆成两次平台调用，中间没有原子性或版本校验；`platform-adapter.py wt-claim-decision` 的 `platform_claimed` 判定基于调用时刻快照。

## 影响
自主 agent 按 scan → 逐个 wt-create 推进时，必然出现"选任务时空闲、开工时被占"。若缺乏稳定的本地 doing 缓存，会反复在已占任务上浪费平台往返。

## 诉求
1. 评估 check+claim 是否可合并为带条件写（compare-and-set）；若平台 API 不支持，提供 clone 冲突重试 guidance。
2. 提供本地 doing 标签的稳定存储（独立于会被每次 scan 覆盖的 `manager-task-source-scan-latest.json`），带打标时间与 holder 字段。
3. 本问题只登记设计与诉求，实现走独立 B1→B2→dev→PR 流程。

> **Freely 治理**：这是 raw issue `raw-20261211T163827Z`。实现前请用 `wt-create --raw-key 20261211T163827Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
