# PRD — pre-commit dedicated helper

## Goal
develop 保护工位的拒绝信息清晰可达，且 guarded merge 路径不受影响。

## 实现方案
1. worktree-common.sh 定义 freely_wt_existing_dedicated_for_branch，排除 primary worktree。
2. 单测 RED→GREEN。

## Dev-Loop Handoff
- owner: I-20261210T080507Z-A
- RED: 基线 helper 未定义
- GREEN: 函数可用且语义正确
