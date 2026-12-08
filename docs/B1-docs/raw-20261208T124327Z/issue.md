---
schema_version: '1'
local_id: raw-20261208T124327Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261208T124327Z-A
platform_ids:
  github:
    issue_id: '5068'
    url: https://github.com/chatterzhao/freely/issues/5068
    synced_at: '2026-12-08T12:43:27Z'
  gitee:
    issue_id: IL1EZD
    url: https://gitee.com/zhaoquan/freely/issues/IL1EZD
    synced_at: '2026-12-08T12:43:27Z'
primary_platform: github
canonical_issue_path: docs/B2-docs/ibm/wt-adopt-pr/raw-20261208T124327Z/issues/I-20261208T124327Z-A.md
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-08T12:43:27Z'
updated_at: '2026-12-08T13:05:00Z'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: closed
promoted_children:
- I-20261208T124327Z-A
source_candidate: docs/B1-docs/raw-20261208T124327Z/candidates.md#C-20261208T124327Z-A
completed_at: '2026-12-08T13:05:00Z'
closeout_note: ''
severity: P1
---

# feat: 封装接手他人 PR 的命令（wt-adopt-pr）

## 现象
Freely 生命周期单向，接手已存在 PR（分支只在远程、raw 已 closed、本地无工位）无合规入口。开源项目外部用户只能提 PR，主人/主人 agent 必须能接手合并。

## 期望
1. 一条命令接手 open PR：正常 wt-create 建工位，用平台 PR 分支填充本地分支，继续更新原 PR。
2. 不放宽任何 gate；重复 PR 识别；doing 认领判定；test 工位同步。

## 验收
9 契约测试全绿；端到端接手一个真实 PR 并合并。
