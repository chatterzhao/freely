---
issue_id: I-20261208T155032Z-A
issue_path: docs/B2-docs/runtime/selfhost-init/raw-20261208T155032Z/issues/I-20261208T155032Z-A.md
phase_state: done_b2_ibm
---
- issue_id: I-20261208T155032Z-A
- issue_path: docs/B2-docs/runtime/selfhost-init/raw-20261208T155032Z/issues/I-20261208T155032Z-A.md
## Implementation Decision Note
- decision: 身份短路 + 临时目录原子替换。
- why_this: rm-then-copy 在 source==target 时删源，失败时破坏现有钩子。
- alternatives_considered: 只加身份短路（拷贝失败仍破坏）；不改（自举持续失败）。
- boundary_non_goals: 不改 hook 内容；不改其它 init 路径。
- residual_risk: 临时目录清理依赖成功路径（失败已清理）。
