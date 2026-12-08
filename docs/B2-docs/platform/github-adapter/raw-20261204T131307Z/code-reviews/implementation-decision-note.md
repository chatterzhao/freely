---
issue_id: I-20261204T131307Z-A
issue_path: docs/B2-docs/platform/github-adapter/raw-20261204T131307Z/issues/I-20261204T131307Z-A.md
phase_state: done_b2_ibm
---
- issue_id: I-20261204T131307Z-A
- issue_path: docs/B2-docs/platform/github-adapter/raw-20261204T131307Z/issues/I-20261204T131307Z-A.md
## Implementation Decision Note
- decision: 无 gh 有 token 时用 REST over HTTPS 读 GitHub；gh 可用时保持原行为。
- why_this: token-only 环境无 gh 时所有 GitHub 读失败，误当作 absence 阻断合并。
- alternatives_considered: 要求必须装 gh（违背自动兼容目标）；读失败当空结果（破坏 fail-closed）。
- boundary_non_goals: 不改凭据发现顺序；不改写入口；不绕过门禁。
- residual_risk: REST 限流；读失败显式 unknown 并记 debt。
