---
schema_version: '1'
local_id: raw-20261211T155247Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261211T155247Z-A
platform_ids:
  gitee:
    issue_id: IL290A
    url: https://gitee.com/zhaoquan/freely/issues/IL290A
    synced_at: ''
  github:
    issue_id: '5464'
    url: https://github.com/chatterzhao/freely/issues/5464
    synced_at: '2026-12-11T15:53:45Z'
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-11T15:52:47Z'
updated_at: '2026-12-11T16:36:58Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children: []
source_candidate: ''
completed_at: '2026-12-11T16:25:00Z'
closeout_note: ''
severity: P1
---

# fix: Platform sync batch — 对齐 3 个已 dropped 但平台仍 open 的 raw issue

## 背景
freely scan (lifecycle-v3) 发现 3 个 raw issue 本地 phase_state=dropped，但双平台 issue 仍为 open：
- raw-20260725T072209Z (gitee IK3YJ0 / github 4075)
- raw-20260807T120649Z (gitee IK7894 / github 4108)
- raw-20261103T063348Z (gitee IKSKUZ / github 4135)

## 目标
通过扫描识别的 platform_sync_batch 工位，统一将这 3 个 raw 的双平台副本状态对齐为已关闭，消除扫描噪声，避免重复 B1 认领。

## 范围
只做平台状态对齐与证据留痕，不修改运行时实现。本地已生成的 dropped 结论与 brainstorms 作为依据。

## 验证
对齐后重新 scan，platform_close 条目应清零。

> **Freely 治理**：这是 raw issue `raw-20261211T155247Z`。实现前请用 `wt-create --raw-key 20261211T155247Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
