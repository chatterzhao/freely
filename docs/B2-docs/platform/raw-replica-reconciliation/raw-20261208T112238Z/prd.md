# PRD: absorbed 待关平台 issue 窄放行

- 交付：freely_wt_raw_absorbed_pending_close_lane（worktree-common.sh）、gate --absorbed-pending-close、pr-create Step 0b sync-debt 日志。
- 判据：local absorbed + promoted_children + 有平台副本 → 只跳过 LOCAL 维度。
- 不变量：平台事实（missing/diverged/ambiguous/no_configured_platforms）仍 block；dropped/proposed 不适用；平台关闭仍由 pr-merge 承担。
