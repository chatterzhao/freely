# PRD — update-ref 判据对齐

## Goal
消除主管工位 develop 被 `update-ref` 移动导致的假脏，恢复流程可推进。

## 实现方案
1. pr-create-guarded / wt-close / pr-merge-guarded 三处解析 primary worktree checkout 分支。
2. checked-out 且 primary 干净 → `git -C <primary> merge --ff-only`；否则 update-ref 或拒绝。
3. 静态契约测试钉住三处判据。

## Dev-Loop Handoff
- owner: I-20261209T113234Z-A
- RED: 基线测试检出三处仍用 `_current_branch`
- GREEN: 三处均用 `_checked_out`（primary）
