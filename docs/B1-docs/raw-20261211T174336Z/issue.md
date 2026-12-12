---
schema_version: '1'
local_id: raw-20261211T174336Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261211T174336Z-A
platform_ids:
  gitee:
    issue_id: IL297L
    url: https://gitee.com/zhaoquan/freely/issues/IL297L
    synced_at: ''
  github:
    issue_id: '5500'
    url: https://github.com/chatterzhao/freely/issues/5500
    synced_at: '2026-12-12T04:23:47Z'
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-11T17:43:37Z'
updated_at: '2026-12-12T04:56:50Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children: []
source_candidate: ''
completed_at: '2026-12-12T04:40:00Z'
closeout_note: ''
severity: P2
---

# fix: 多 agent 并发下 pr-create 的 develop two-dot diff 误判反复阻塞

## 根因
多个 agent/沙箱并跑时 develop 持续前进。pr-create-guarded 与 governance-merge-gate 用 develop..HEAD（two-dot）判定 dropped/实现变更，分支一旦落后 develop 若干提交，就会把上游提交算成反向差异，导致 'dropped 但含 code 文件' 等误判；本会话在两条任务上各遇到 2-3 次，需反复 merge develop 并重新推 PR。
## 影响
自主 agent 频繁被门禁误判打断，需人工式重试循环，浪费 token 并拉长生命周期；与此前 raw-20261114T065554Z 记录的 two-dot 坑同类，但门禁未在 pr-create 路径自动先 merge。
## 修复方案
pr-create-guarded 在 dry-run gate 前先 fast-forward 合并 origin/develop 到工位并同步 test 工位（或 gate 改用 develop...HEAD three-dot / merge-base 判据），避免把上游提交算成本分支变更。保持 gate 强度不变。

> **Freely 治理**：这是 raw issue `raw-20261211T174336Z`。实现前请用 `wt-create --raw-key 20261211T174336Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
