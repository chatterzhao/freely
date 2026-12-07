# Implementation Decision Note — I-20261201T055620Z-A

- issue_id: I-20261201T055620Z-A

## Implementation Decision Note

- decision: 新增 `detected_git_remote_platforms()`（解析 git remote URL），`guarded_pr_update` 顶部交叉校验；远端平台未配置则返回 success=False 并指明。
- why_this: 「配置」与「真实远端」两个来源漂移时，静默单平台并返回全绿误导；显式 fail-closed 最小且安全，不改正常路径。
- alternatives_considered: (1) 自动并入 remote 平台——可能越权写用户未启用平台；(2) 每次 guarded 前刷新工位配置——跨进程写配置，超 scope。
- boundary_non_goals: 不自动写配置；不自动增加平台；不改正常双平台路径。
- residual_risk: 若 git remote 命名含 github.com 但用户仅想同步 gitee，会 fail-closed 提醒——期望行为（提示而非越权）。
- verdict: pass
