# Implementation Decision Note — I-20261207T035240Z-A

- issue_id: I-20261207T035240Z-A

## Implementation Decision Note

- decision: pre-commit.sh 非 primary worktree 段的 pretests-gate 调用包 MERGE_HEAD 守卫，merge 完成时置 pretests_rc=0。
- why_this: 对齐 test-pre-merge/main/develop 的既有 MERGE_HEAD 用法；feature 自身 completion 已在非 merge 提交门禁，merge 只放行。
- alternatives_considered: (1) pretests-gate 内部按 merge-base 作用域——跨层复杂；(2) 移除 pre-commit pretests-gate——削弱前沿拦截。
- boundary_non_goals: 不改 test-pre-merge/main/develop 既有逻辑；不削弱正常提交门禁。
- residual_risk: 若 feature 在 merge 提交中夹带自身新 completed issue 而未先在非 merge 提交门禁，会漏检——但正常流程是先非 merge 提交 completed。
- verdict: pass