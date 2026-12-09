---
candidate_id: C-20261208T112238Z-A
status: promoted
source_raw: raw-20261208T112238Z
created_at: 2026-12-08
milestone: M-20261208T112238Z-A
---

## C-20261208T112238Z-A: absorbed 待关平台 issue 窄放行解除死锁

- candidate_format_version: v2
- title: pr-create 副本对账对 absorbed 待关 issue 只跳过 LOCAL 维度
- status: promoted
- design_verdict: 设计完整
- anchor_refs: pr-create-guarded:112；raw_closeout_gate.py:249-254；worktree_common.sh dropped docs-only lane
- decision_reason: 复用已验证的 lane helper + gate flag 模式，改动最小且平台事实仍 fail-closed
- acceptance_criteria:
  - 新增 freely_wt_raw_absorbed_pending_close_lane helper（absorbed + promoted_children）
  - gate --absorbed-pending-close 只跳过 LOCAL 维度，平台事实仍 block
  - pr-create Step 0b 记录 sync-debt allowance
  - 契约测试：flag 存在、helper 存在、pr-create 放行日志、平台事实不 waiver
- promotion_gate: RED→GREEN 全绿；不放宽任何平台事实维度
- promoted_issue_id: I-20261208T112238Z-A
- promoted_issue_path: docs/B2-docs/platform/raw-replica-reconciliation/raw-20261208T112238Z/issues/I-20261208T112238Z-A.md
- milestone: M-20261208T112238Z-A
