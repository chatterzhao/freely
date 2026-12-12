---
issue_id: I-20261210T052725Z-A
issue_path: docs/B2-docs/worktree/foreign-merge-attribution/raw-20261210T052725Z/issues/I-20261210T052725Z-A.md
phase_state: done_b2_ibm
---
- issue_id: I-20261210T052725Z-A
- issue_path: docs/B2-docs/worktree/foreign-merge-attribution/raw-20261210T052725Z/issues/I-20261210T052725Z-A.md
## Implementation Decision Note
- decision: has_merge 用 second parent 祖先证明；新增 superseded_by_foreign_merge + archive ref 收口路径。
- why_this: 并行实现的 patch-id 天然不等价；按 archive 证据收口可恢复且不制造噪声 raw。
- alternatives_considered: 放宽 equivalent——掩盖差异，否决；伪造新 raw——制造噪声，否决。
- boundary_non_goals: 本分支合并后追加场景的保护不变；archive 只存 ref 不建分支。
- residual_risk: archive ref 需运维自行保留；不自动 GC 保护。
## Review Verdict
- reviewer: reviewer_01
- verdict: pass
- summary: AT-001 覆盖 foreign 归类与 own-merge 未被伪造。
