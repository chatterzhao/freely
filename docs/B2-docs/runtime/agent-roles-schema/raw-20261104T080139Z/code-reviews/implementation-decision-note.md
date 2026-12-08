---
issue_id: I-20261104T080139Z-A
issue_path: docs/B2-docs/runtime/agent-roles-schema/raw-20261104T080139Z/issues/I-20261104T080139Z-A.md
phase_state: completed
---

- issue_id: I-20261104T080139Z-A
- issue_path: docs/B2-docs/runtime/agent-roles-schema/raw-20261104T080139Z/issues/I-20261104T080139Z-A.md

# Implementation Decision Note

- decision: 新增 `contracts/agents/roles.schema.yaml` 与 `agent_roles_validate.py`（tomllib + yaml 轻量校验，fail-closed）。
- why_this: IKSWBW 指出角色与 skill 路由缺 schema/版本、失败静默兜底；本轮先交付 schema 与校验器最小切片。
- alternatives_considered: 引入 jsonschema 依赖（环境不可用，且需新增依赖）；生成 agent-*.md（超出切片）。均不采用。
- boundary_non_goals: 不改 slot/pool（agent-table.toml）；不生成 agent-*.md；不改运行时路由行为。
- residual_risk: 路由层接入校验器留待后续；本轮校验器可独立验证。
