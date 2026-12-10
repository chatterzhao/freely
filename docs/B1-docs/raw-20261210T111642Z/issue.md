---
schema_version: '1'
local_id: raw-20261210T111642Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261210T111642Z-A
platform_ids:
  gitee:
    issue_id: IL1YGV
    url: https://gitee.com/zhaoquan/freely/issues/IL1YGV
    synced_at: ''
  github:
    issue_id: '5299'
    url: https://github.com/chatterzhao/freely/issues/5299
    synced_at: ''
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-10T11:16:42Z'
updated_at: '2026-12-10T19:21:03+08:00'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: open
promoted_children: []
source_candidate: docs/B1-docs/raw-20261210T111642Z/candidates.md#C-20261210T111642Z-A
completed_at: '2026-12-10T19:30:00Z'
closeout_note: ''
severity: P1
---

# fix: usage 声明的 freely task-scan 命令无分派实现，执行报 unknown command

## 现象

`freely` 的 usage/help 文本声明了 `freely task-scan [--project <abs_path>] [--json]`（runtime 第 1098 行，且 `freely` 无参输出也列出该命令），但实际执行返回 `unknown command: task-scan`，并打印整段 usage 后退出。

复现：
```
$ freely task-scan --json
[ERROR] unknown command: task-scan
```

## 证据

- `docs/system/workspace/scripts/runtime/freely:1098` 的 usage 文本包含 `freely task-scan ...`
- 命令分派 `docs/system/workspace/scripts/runtime/freely:27104` 附近只有 `task-source-scan) cmd_task_source_scan "$@" ;;`，没有 `task-scan` 的 case 分支，也没有定义 `cmd_task_scan`。
- `freely task-source-scan --json` 可以正常工作，说明能力本身存在，只是 `task-scan` 入口缺失。

## 影响

按 freely 规范，AI 从 scan 获取任务，AGENTS.md / skill 文档和 raw issue 中多次引导使用 `freely task-scan --json`（例如 raw-20260507T073000Z 的实现说明）。该命令不可用会误导 agent 退回翻文档或误用 `task-source-scan`，增加 token 成本并破坏 "一次 scan 给出生命周期定位" 的设计（见 scan-lifecycle-design.md）。

## 期望修复

二选一并与 usage/文档保持一致：
1. 实现 `task-scan` 分派（可落到 lifecycle scan 或委托 `cmd_task_source_scan`），保证 `freely task-scan --json` 与文档行为一致；或
2. 若该命令已废弃，则从 usage 文本、AGENTS.md 和相关 skill/raw 文档中同步移除，避免继续暴露不可用命令。

修复需配套 RED 测试：断言 `freely task-scan --json` 不再返回 unknown command（或断言 usage 不再出现该命令）。

> **Freely 治理**：这是 raw issue `raw-20261210T111642Z`。实现前请用 `wt-create --raw-key 20261210T111642Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
