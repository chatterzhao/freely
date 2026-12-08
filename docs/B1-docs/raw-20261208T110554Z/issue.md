---
schema_version: '1'
local_id: raw-20261208T110554Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261208T110554Z-A
platform_ids:
  github:
    issue_id: '5036'
    url: https://github.com/chatterzhao/freely/issues/5036
    synced_at: ''
  gitee:
    issue_id: IL1EFX
    url: https://gitee.com/zhaoquan/freely/issues/IL1EFX
    synced_at: '2026-12-08T11:19:17Z'
primary_platform: github
canonical_issue_path: docs/B2-docs/platform/raw-replica-reconciliation/raw-20261208T110554Z/issues/I-20261208T110554Z-A.md
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-08T11:05:54Z'
updated_at: '2026-12-08T11:21:38Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261208T110554Z-A
source_candidate: ''
completed_at: '2026-12-08T11:20:00Z'
closeout_note: ''
severity: P1
---

# fix: raw 关单与 pr-create 互为前置致合并死锁

## 现象
吃狗粮修复 raw-20261208T105104Z 时，代码已 RED→dev→GREEN 全绿，但无法提 PR：`pr-create-guarded` Step 0b 的 raw replica reconciliation 要求平台 issue 已 closed（本地 phase_state=absorbed → 投影 state=closed，平台 open → content_diverged）；执行 `issue-sync promote-finalize` 关平台时，raw_closeout_gate 又要求「产物已在 develop 或存在指向 develop 的 open PR」——而 PR 还没创建。两者互为前置，形成死锁。

## 根因
- `raw-reconciliation-gate.py:60` 的 `_local_record` 用 `phase_state` 作为 state 投影，absorbed → closed。
- `raw_closeout_gate.py:184-192` 的 committed 检查要求 develop 可达或 open PR。
- pr-create 的 phase_gate 又只允许 absorbed（proposed 被拒）。
三者组合后不存在满足全部条件的顺序。

## 证据
- `freely pr-create-guarded` → `[PR-CREATE] raw replicas are inconsistent`，diagnostic=local content_diverged（local state=closed, platform state=open）。
- `freely issue-sync promote-finalize 20261208T105104Z` → `[关闭拒绝] 产物既不在 develop，也无指向 develop 的 open PR`。
- `gh pr list --head fix/raw-20261208T105104Z-gitee-search-state-all --base develop --state open` → 空。

## 期望
1. 明确合法顺序并统一门禁：建议 pr-create 的 replica reconciliation 对「本地 absorbed + 平台 open + 有 promoted_children + B1 终态已提交」放行（记 sync-debt），允许先建 PR → merge → 再由 promote-finalize 关闭平台。
2. 或让 closeout gate 在 `expect_absorbing` 路径不再要求 open PR/develop 可达，改由 pr-merge 阶段承担平台关闭。
3. 补回归：一个完整 fix lane 能从 raw absorbed 走到 pr-create → merge → platform close，无死锁。

## 研究边界（不实现）
本 issue 只记录发现。修复需在专属 fix 工位执行。

> **Freely 治理**：这是 raw issue `raw-20261208T110554Z`。实现前请用 `wt-create --raw-key 20261208T110554Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
