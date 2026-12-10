---
schema_version: '1'
local_id: raw-20261210T112350Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261210T112350Z-A
platform_ids:
  gitee:
    issue_id: IL1YIE
    url: https://gitee.com/zhaoquan/freely/issues/IL1YIE
    synced_at: ''
  github:
    issue_id: '5303'
    url: https://github.com/chatterzhao/freely/issues/5303
    synced_at: ''
primary_platform: github
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-10T11:23:50Z'
updated_at: '2026-12-10T12:03:04Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children: []
source_candidate: ''
completed_at: '2026-12-10T11:40:00Z'
closeout_note: ''
severity: P2
---

# fix: freely --help 顶层为 raw-issue-pull 声明了不存在的 --project 参数

## 现象
`freely --help` 顶层用法表写的是：
`freely raw-issue-pull --raw-key <key> [--project <abs_path>] [--target <dir>]`

但 `freely raw-issue-pull --help` 与实现只接受 `--target` 和 `--platform`，没有 `--project`。实际操作 `freely raw-issue-pull --raw-key X --project /path` 报 `Unknown: --project` 并打印用法后退出。

## 复现
1. `freely --help | grep raw-issue-pull` → 显示含 `--project <abs_path>`
2. `freely raw-issue-pull --raw-key 20261210T050048Z --project /root/workspace/freely` → `Unknown: --project`

## 影响
按顶层帮助操作的开发者会得到一个立即失败的命令；帮助契约与实现不一致。这是 dogfood 自举中按帮助文档操作 raw issue 时实际踩到的。

## 期望
两处帮助一致：要么移除顶层 help 的 `--project`，要么实现它（与其他 `--project` 命令语义一致）。

> **Freely 治理**：这是 raw issue `raw-20261210T112350Z`。实现前请用 `wt-create --raw-key 20261210T112350Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
