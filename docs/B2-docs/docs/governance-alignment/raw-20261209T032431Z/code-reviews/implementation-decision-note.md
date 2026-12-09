---
issue_id: I-20261209T032431Z-A
issue_path: docs/B2-docs/docs/governance-alignment/raw-20261209T032431Z/issues/I-20261209T032431Z-A.md
phase_state: in_dev
---

- issue_id: I-20261209T032431Z-A

## Implementation Decision Note

- decision: 宪法 §7 改为 ACP-adapter 模型，只写行为边界；§9/LAWS §7 同步术语。
- why_this: 宪法是硬约束，不应承载工具族/alias 清单；tools.md/tool-registry.toml 已是真源。
- alternatives_considered: 把 family 清单写进宪法（细节侵入硬约束）；只改 tools.md（宪法继续冲突）。均否决。
- boundary_non_goals: 不改 runtime 行为；不改 PROJECT_INTENT；不新增工具清单。
- residual_risk: 未来若 tools.md 再漂移，需同步宪法边界表述；由文档契约测试兜底。
