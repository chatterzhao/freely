---
schema_version: '1'
local_id: raw-20261211T164424Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261211T155247Z-A
platform_ids:
  gitee:
    issue_id: IL295E
    url: https://gitee.com/zhaoquan/freely/issues/IL295E
    synced_at: ''
  github:
    issue_id: '5472'
    url: https://github.com/chatterzhao/freely/issues/5472
    synced_at: '2026-12-11T16:45:25Z'
primary_platform: gitee
canonical_issue_path: docs/B2-docs/cli/platform-sync-batch/raw-20261211T155247Z/issues/I-20261211T155247Z-A.md
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-11T16:44:24Z'
updated_at: '2026-12-11T16:57:29Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children: []
source_candidate: ''
completed_at: '2026-12-11T16:48:00Z'
closeout_note: ''
severity: P1
---

# fix: 关闭 3 个已对齐 B1 终态但平台仍 open 的 raw 副本

## 背景
raw-20260725T072209Z / raw-20260807T120649Z / raw-20261103T063348Z 的 B1 dropped 终态证据已由 raw-20261211T155247Z 补齐并合并 develop，closeout gate 已可放行；但双平台副本仍为 open，scan 持续报 platform_close。

## 目标
在 fix 工位调用 `freely issue-sync close` 对齐上述 3 个 raw 的双平台副本，验证 scan 的 platform_close 清零。

## 范围
仅平台状态对齐，不改任何运行时或治理判据；本地 B1 终态已落盘并经 PR 合并。

> **Freely 治理**：这是 raw issue `raw-20261211T164424Z`。实现前请用 `wt-create --raw-key 20261211T164424Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
