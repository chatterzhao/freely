---
issue_id: I-20261209T113234Z-A
issue_path: docs/B2-docs/git-worktree/branch-pr/raw-20261209T113234Z/issues/I-20261209T113234Z-A.md
phase_state: in_dev
---

- issue_id: I-20261209T113234Z-A

## Implementation Decision Note

- decision: 三处 update-ref 前解析 primary worktree 的 checkout 分支；命中则校验 primary 干净并走 `git -C <primary> merge --ff-only`，否则保留 update-ref。
- why_this: 当前分支判据在 fix 工位永远不成立；primary checkout 判据是 wt-create 已验证的正确语义。
- alternatives_considered: 全局禁用 update-ref（破坏非 checkout 同步）；保留现状（继续假脏）。均否决。
- boundary_non_goals: 不改 git 配置；不改 protected branch 语义；不改其它脚本。
- residual_risk: primary worktree 解析依赖 git worktree list 顺序；与 wt-create 既有实现一致。
