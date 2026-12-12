---
schema_version: '1'
local_id: raw-20261210T135411Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261210T135411Z-A
platform_ids:
  gitee:
    issue_id: IL1Z1D
    url: https://gitee.com/zhaoquan/freely/issues/IL1Z1D
    synced_at: '2026-12-12T17:50:00Z'
  github:
    issue_id: '5352'
    url: https://github.com/chatterzhao/freely/issues/5352
    synced_at: '2026-12-12T17:50:00Z'
primary_platform: gitee
canonical_issue_path: docs/B2-docs/platform/pr-gate-intake-unreachable/raw-20261210T135411Z/issues/I-20261210T135411Z-A.md
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-10T13:54:11Z'
updated_at: '2026-12-12T17:50:00Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: open
promoted_children:
- I-20261210T135411Z-A
source_candidate: ''
completed_at: '2026-12-12T18:00:00Z'
closeout_note: ''
severity: P1
---

# fix: pr-merge-guarded 在 intake 不可达时误判无 PR

来源 gitee IL1Z1D / github #5352。

## 复盘结论
- adapter 的 pr-open-check 已区分「找到 PR(exit0) / 确认无 PR(exit2) / 平台读取失败(exit1)」，但 pr-merge-guarded 把 exit1 折叠成「no open PR」并阻断合并。
- 修复：新增可测试的 pr_gate_decision.decide()；exit1 → debt_continue（记 sync-debt 后继续），exit2 → 唯一硬阻断。
- 新增 3 条回归测试，覆盖决策契约、adapter fail-closed 与 gitee PR 在 github 不可达时仍被发现。
