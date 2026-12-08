---
issue_id: I-20261208T145938Z-A
issue_path: docs/B2-docs/worktree/develop-ref-sync/raw-20261208T145938Z/issues/I-20261208T145938Z-A.md
phase_state: done_b2_ibm
---
- issue_id: I-20261208T145938Z-A
- issue_path: docs/B2-docs/worktree/develop-ref-sync/raw-20261208T145938Z/issues/I-20261208T145938Z-A.md
## Implementation Decision Note
- decision: pr-create Step 1b 复用 pr-merge 的 checked-out ff-only 模式；hook 新增共享冲突标记 fail-closed guard；pr-merge 增加同 raw 重复 merge 幂等保护。
- why_this: 同一「update-ref 只改 ref 不改工作区」风险在 pr-merge/wt-create 已有验证过的修复，直接复用风险最低；残留冲突标记此前零检测，需补 fail-closed 边界。
- alternatives_considered: 只读 origin/develop 替代本地 ref（Option B，影响多命令判据模型，否决）；放宽 develop 保护（违背 CONSTITUTION，否决）；删除历史 merge commit（issue 边界禁止，否决）。
- boundary_non_goals: 历史 merge 删除、develop 保护放宽、pr-create Step 3 --no-rebase 语义、多命令判据模型改造、第二套 merge 判定真源。
- residual_risk: hook guard 用行首标记判据，可能误伤文档中的示例冲突块；测试中覆盖干净文件与含标记文件两态。重复 merge 保护按 raw key 判定，跨 raw 的重复 merge 不在本 lane 范围。
