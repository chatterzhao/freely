---
issue_id: I-20261209T023737Z-A
issue_path: docs/B2-docs/git-worktree/branch-pr/raw-20261209T023737Z/issues/I-20261209T023737Z-A.md
phase_state: done_b2_ibm
---

- issue_id: I-20261209T023737Z-A
- issue_path: docs/B2-docs/git-worktree/branch-pr/raw-20261209T023737Z/issues/I-20261209T023737Z-A.md

## Implementation Decision Note
- decision: 在 pr-create 封装（guarded_pr_update）push 前新增按 raw key 的全状态跨平台 PR 检查（检查A），并在 diverged fail-closed 时复用同一引导（检查B）；判定/引导以 pr_lifecycle 纯函数承载。
- why_this: 复用既有 handler 与 classify 语义，纯函数可 RED/GREEN 单测；与 wt-adopt-pr raw-key 判重先例一致；最小侵入且不放宽门禁。
- alternatives_considered: bash 层实现（难测、跨平台反模式）；独立脚本（门禁/审计分散，违背封装在 pr-create 内）。
- boundary_non_goals: 不实现 PR 收养；不改 classify_branch 语义；不自动关闭他人 PR；不静默 force push。
- residual_risk: 平台读取受网络/认证影响，读取失败按 unknown/debt fail-closed；handler.list_prs 的字段映射需与 GitHub/Gitee API 对齐。
