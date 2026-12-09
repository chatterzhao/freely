# Candidates

## C-20261209T113234Z-A: update-ref 判据改为「主管工位 checkout」

- candidate_format_version: v2
- title: 三处 update-ref 统一按 primary worktree checkout 分支判定
- status: promoted
- decision_reason: 当前分支判据在 fix 工位永远不成立，导致主管 develop 假脏并阻塞流程
- next_action: 修 pr-create-guarded / wt-close / pr-merge-guarded；补静态契约测试
- revisit_trigger: N/A
- acceptance_criteria:
  - 三处 update-ref 前均解析 primary worktree 的 checkout 分支
  - checked-out 分支走 `git -C <primary> merge --ff-only`，且先检查 primary 干净
  - 非 checked-out 分支仍可 update-ref
- promotion_gate: B1 判定继续，实测证据充分
- open_questions: []
- design_verdict: 实现未完成（IL1DX3 只修一半）
- anchor_refs:
  - docs/system/workspace/scripts/worktree/pr-create-guarded:173
  - docs/system/workspace/scripts/worktree/wt-close:1759
  - docs/system/workspace/scripts/worktree/pr-merge-guarded:894
  - docs/system/workspace/scripts/worktree/wt-create:1069
- promoted_issue_id: I-20261209T113234Z-A
- promoted_issue_path: docs/B2-docs/git-worktree/branch-pr/raw-20261209T113234Z/issues/I-20261209T113234Z-A.md
- milestone: M-20261209T113234Z-A
- session_refs: []
