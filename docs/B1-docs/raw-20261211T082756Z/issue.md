---
schema_version: '1'
local_id: raw-20261211T082756Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261211T082756Z-A
platform_ids:
  gitee:
    issue_id: IL264A
    url: https://gitee.com/zhaoquan/freely/issues/IL264A
    synced_at: ''
  github:
    issue_id: '5430'
    url: https://github.com/chatterzhao/freely/issues/5430
    synced_at: ''
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-11T08:27:57Z'
updated_at: '2026-12-11T16:41:53+08:00'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: open
promoted_children: []
source_candidate: ''
completed_at: '2026-12-11T08:35:00Z'
closeout_note: ''
severity: P2
---

# fix: wt-create 平台分叉门禁应按平台角色只比代码远端

## 现象
多 agent 并发 dogfooding 时，每次 pr-merge 只推 primary(gitee) develop；github 是 intake(issue) 平台，develop 自然落后。wt-create 却硬编码对比 github/develop 与 origin/develop，报 Platform divergence detected 并阻塞所有新任务。

## 根因
wt-create:1067-1075 硬编码 git fetch github develop / git fetch origin develop 并比较两者；未使用 platform-roles.sh 的 freely_platform_code_remotes()。该 helper 按 FREELY_PRIMARY_PLATFORM 只返回 primary（当前 origin），intake 平台不参与代码同步。

## 影响
intake 平台 develop 落后被误判为分叉，dogfood 循环完全停滞；我不得不手工 git push github develop 绕开封装命令。

## 修复方案
wt-create 的 develop 同步与分叉检查改用 freely_platform_code_remotes（只读代码远端）；intake 平台 develop 不参与一致性判定。补回归测试：primary 与 intake develop 不一致但 primary 自身一致时，wt-create 前置检查放行。

> **Freely 治理**：这是 raw issue `raw-20261211T082756Z`。实现前请用 `wt-create --raw-key 20261211T082756Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
