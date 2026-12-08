---
issue_id: I-20261208T050226Z-A
issue_path: docs/B2-docs/gate/develop-ff-before-merge/raw-20261208T050226Z/issues/I-20261208T050226Z-A.md
phase_state: done_b2_ibm
---
- issue_id: I-20261208T050226Z-A
- issue_path: docs/B2-docs/gate/develop-ff-before-merge/raw-20261208T050226Z/issues/I-20261208T050226Z-A.md
## Implementation Decision Note
- decision: gate/merge 前 ancestor 检查 + update-ref ff 本地 develop；PR 关闭移到 push 成功后；裸 freely 改绝对路径。
- why_this: 基线绑定最新 origin 才不会被并发合并误判；PR 必须在 push 成功后才关，避免破窗状态。
- alternatives_considered: git merge --ff-only（会切分支，worktree 中不可用，否决）；waiver（边界禁止，否决）。
- boundary_non_goals: 不改变 develop 受保护约束；不引入 waiver；不改 develop-push 语义。
- residual_risk: ff 只在 ancestor 时执行；diverged 时告警并保留本地 ref（安全降级）。
