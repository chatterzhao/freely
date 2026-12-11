---
issue_id: I-20261210T130200Z-A
issue_path: docs/B2-docs/config/acp-tool-config/raw-20261210T130200Z/issues/I-20261210T130200Z-A.md
phase_state: done_b2_ibm
---

- issue_id: I-20261210T130200Z-A
- issue_path: docs/B2-docs/config/acp-tool-config/raw-20261210T130200Z/issues/I-20261210T130200Z-A.md

## Implementation Decision Note

- decision: 在 tool_dir() 中优先读取 ACP overlay 的 [<tool>.skill].dir（展开 HOME），未命中回退既有硬编码 case，仍无则返回空。
- why_this: 配置已是能力权威声明，让消费者读取可通用支持所有 ACP 工具；保留硬编码回退确保零回归；不新增真源。
- alternatives_considered: B 逐工具硬编码（真源分裂、配置改动不生效）；C 改 tool-registry（两个真源、改动面大）。
- boundary_non_goals: 不改 commands.md；不改 tool-registry；不处理其他命令的 overlay 覆盖问题；不删既有 case。
- residual_risk: 用 python3 tomllib 读取配置引入一次进程调用；仅展开 HOME，其他变量保留，避免意外展开。
