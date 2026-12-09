---
issue_id: I-20261209T080904Z-A
issue_path: docs/B2-docs/config/tool-registry/raw-20261209T080904Z/issues/I-20261209T080904Z-A.md
phase_state: in_dev
---

- issue_id: I-20261209T080904Z-A

## Implementation Decision Note

- decision: 抽出共享 fork_mode_for()，由 registry 的 session.fork_mode / supports_fork + launch_kinds 驱动，两校验器共用；4 个内建工具显式声明 fork_mode 保持原结论。
- why_this: 两处硬编码 dict 是重复真源且绕过 registry 声明；共享 helper 一次修复同时满足一致性与声明驱动。
- alternatives_considered: (A) 同步两处 dict — 长期仍漂移；(B) 只修一个校验器 — 两处结论不一致。均否决。
- boundary_non_goals: 不改 ACP 运行时 fork 行为；不改 supports_fork 既有值；不引入跨 worktree shell 依赖。
- residual_risk: 显式 fork_mode 需随新工具人工维护；现有 4 工具已显式声明，风险可控。
