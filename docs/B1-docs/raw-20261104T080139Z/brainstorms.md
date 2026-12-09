---
b1_id: B1-20261104T080139Z
phase_state: completed
source_raw: raw-20261104T080139Z
produced_candidate: C-20261104T080139Z-A
created_at: 2026-11-04
---
# B1_IBM: agent 角色与 skill 路由 schema

## 0. 设计意图审计
关键词：`agent-roles.toml` / schema / 路由失败兜底 → raw 正文；`contracts/` 目录已存在。
锚点：Gitee IKSWBW 原文「agent 角色与 skill 路由缺少 schema 与版本」；现有 `docs/system/workspace/agents/agent-roles.toml`（3 角色）。
判定：实现缺失（无 schema、无校验器、路由失败静默兜底）。
- 二元决策：继续（新增 contracts/agents/roles.schema.yaml + agent_roles_validate.py 校验器；失败即报错，不默认兜底）。证据：平台原文与现有 agent-roles.toml。无其它 issue 覆盖。
## 0.1 四问
Q1 与 contracts/ 既有模式一致；Q2 门禁强度提高（fail-closed）；Q3 无降级；Q4 无第二真源（schema 单一定义）。
## Decision: 最小切片：schema + 校验器
## Candidate
- candidate_id: C-20261104T080139Z-A
- status: promoted
- milestone: M-20261104T080139Z-A
