---
schema_version: '1'
local_id: raw-20261210T135849Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261210T135849Z-A
platform_ids:
  github:
    issue_id: '5358'
    url: https://github.com/chatterzhao/freely/issues/5358
    synced_at: ''
  gitee:
    issue_id: IL1ZCP
    url: https://gitee.com/zhaoquan/freely/issues/IL1ZCP
    synced_at: ''
primary_platform: github
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-10T13:58:49Z'
updated_at: '2026-12-11T06:51:52Z'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: closed
promoted_children: []
source_candidate: ''
completed_at: '2026-12-11T06:50:00Z'
closeout_note: ''
severity: P2
---

# fix: pr-create-guarded 帮助声明 --title/--body/--base 但实现只读位置参数

## 现象
`freely --help` 与内部 usage 均声明 `freely pr-create-guarded [--title <title>] [--body <body>] [--base <branch>]`；按帮助传 `--title "..." --body "..."` 时脚本把 `--body` 当成第 2 个位置参数（body），第 3 个位置参数（base）缺失，phase_gate.py 报 `argument --base: expected one argument`，PR 创建失败。

## 根因
`docs/system/workspace/scripts/worktree/pr-create-guarded` 用 `title="${1:-}"; body="${2:-}"; base="${3:-develop}"` 读位置参数，和帮助声明的 flag 接口不一致。

## 影响
遵循官方文档的第一步就被误导，dogfood 中按帮助调用直接失败，必须读源码才知道要用位置参数。

## 期望
帮助与实现统一：要么实现真正解析 `--title/--body/--base`，要么修改帮助为位置参数形式并保留向后兼容。

> **Freely 治理**：这是 raw issue `raw-20261210T135849Z`。实现前请用 `wt-create --raw-key 20261210T135849Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
