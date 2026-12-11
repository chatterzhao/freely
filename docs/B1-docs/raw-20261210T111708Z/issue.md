---
schema_version: '1'
local_id: raw-20261210T111708Z
kind: raw
phase_state: dropped
absorbed_into: ''
platform_ids:
  gitee:
    issue_id: IL1YGY
    url: https://gitee.com/zhaoquan/freely/issues/IL1YGY
    synced_at: ''
  github:
    issue_id: '5486'
    url: https://github.com/chatterzhao/freely/issues/5486
    synced_at: '2026-12-11T17:44:23Z'
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-10T11:17:09Z'
updated_at: '2026-12-11T17:47:10Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children: []
source_candidate: ''
completed_at: '2026-12-11T17:45:00Z'
closeout_note: evidence-backed dropped：task-scan 别名已由 2f1f04cc1 (raw-20261210T111642Z)
  实现
severity: P2
---

# docs: task-scan in help but not dispatched

## 现象
'freely --help' 列出 'freely task-scan [--project <abs_path>] [--json]' 为合法命令，但执行报 '[ERROR] unknown command: task-scan'。只有 'freely task-source-scan' 被 dispatch（runtime/freely:27256）。

## 根因
- docs/system/workspace/scripts/runtime/freely:1105 usage() 广告了 task-scan。
- runtime/freely:27256 只 dispatch task-source-scan，无 task-scan case。
- 全仓 grep：task-scan 只出现在 usage、旧 B1 文档和一份 RED log，没有实现。git log 显示 056b2e576 曾实现，后续回归丢失。

## 影响
按文档使用 scan 入口的 agent（B1 文档 raw-20260507T073000Z / raw-20260617T090408Z、task-mode id:<scan-id>）无法从 scan 获取任务；唯一可用路径是 task-source-scan。

## 修复方案
实现 task-scan 为稳定的公开别名，委托 task-source-scan 并输出相同 JSON，保持文档契约不破坏。

> **Freely 治理**：这是 raw issue `raw-20261210T111708Z`。实现前请用 `wt-create --raw-key 20261210T111708Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
