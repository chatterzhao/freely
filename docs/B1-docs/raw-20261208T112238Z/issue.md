---
schema_version: '1'
local_id: raw-20261208T112238Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261208T112238Z-A
platform_ids:
  gitee:
    issue_id: IL1EI4
    url: https://gitee.com/zhaoquan/freely/issues/IL1EI4
    synced_at: ''
  github:
    issue_id: '5041'
    url: https://github.com/chatterzhao/freely/issues/5041
    synced_at: ''
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-08T11:22:38Z'
updated_at: '2026-12-08T22:38:02+08:00'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: open
promoted_children:
  - I-20261208T112238Z-A
source_candidate: ''
completed_at: '2026-12-08T14:40:00Z'
closeout_note: ''
severity: P2
---

# fix: pr-create 对 absorbed 待关平台 issue 放行解除死锁

## 现象
吃狗粮时发现：pr-create-guarded Step 0b 要求 raw replica 一致（本地 phase_state=absorbed 投影 state=closed，平台 issue 仍 open → content_diverged）；而 issue-sync promote-finalize 关平台时 raw_closeout_gate 要求「产物已在 develop 或存在指向 develop 的 open PR」。两者互为前置，任何新 fix lane 都无法提 PR。该问题原登记为 raw-20261208T110554Z / Gitee IL1EFX / GitHub #5036，但平台已关闭且 develop 无对应实现，故重新登记推进。

## 根因
- raw-reconciliation-gate._local_record 用 phase_state 投影 state，absorbed → closed。
- raw_closeout_gate committed 检查要求 develop 可达或 open PR。
- pr-create phase_gate 只允许 absorbed。

## 修复方案
在 pr-create-guarded 中，对「本地 absorbed + 平台 open + 有 promoted_children + B1 终态已提交」的窄场景放行副本一致性门禁，记 sync-debt；平台关闭仍由 pr-merge 阶段承担，不删除/放宽其它门禁维度。

## 验收
fix lane 从 raw absorbed 可完成 pr-create → pr-review → pr-merge → 平台关闭，无死锁；补回归测试。

> **Freely 治理**：这是 raw issue `raw-20261208T112238Z`。实现前请用 `wt-create --raw-key 20261208T112238Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
