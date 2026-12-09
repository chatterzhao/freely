---
issue_id: I-20261209T080757Z-A
issue_path: docs/B2-docs/config/tool-registry/raw-20261209T080757Z/issues/I-20261209T080757Z-A.md
phase_state: in_dev
---

- issue_id: I-20261209T080757Z-A

## Implementation Decision Note

- decision: 新增 slot_base_tool.resolve_base_tool，以 registry 工具名/alias 最长前缀解析；query CLI、runtime validator、harness_config 共用。
- why_this: 硬编码 [a-z]+ 与首段切分拒绝合法工具名且各处结果分歧；registry 是唯一注册真源。
- alternatives_considered: 放宽正则（仍脱节）；只改校验器（其它点仍错）。均否决。
- boundary_non_goals: 不改 registry 文件；不改 slot 目录格式；不改 auth 逻辑。
- residual_risk: 其它 `%%-*` 站点尚未全部收敛，本轮先覆盖校验/解析主路径。
