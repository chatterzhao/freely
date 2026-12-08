---
issue_id: I-20261207T100345Z-A
issue_path: docs/B2-docs/gate/cross-platform-contract-gate/raw-20261207T100345Z/issues/I-20261207T100345Z-A.md
phase_state: done_b2_ibm
---
- issue_id: I-20261207T100345Z-A
- issue_path: docs/B2-docs/gate/cross-platform-contract-gate/raw-20261207T100345Z/issues/I-20261207T100345Z-A.md
## Implementation Decision Note
- decision: 单一真源契约文档 + 修 CP-005 + CP-007 契约规则 + 清 4 个 CP-001 + CI_CORE/pr-create/freely 命令接线。
- why_this: 约束既没进 AI 必读上下文也没接 fail-closed 门禁；单一真源 + 门禁是系统性修复。
- alternatives_considered: 再修一个 bash（治标，否决）；放宽规则让 CI 绿（违反 raw 期望，否决）；一次性清 36 个 CP-007 .py（超范围，改为契约规则渐进）。
- boundary_non_goals: 不三平台实测（需用户）；不放宽既有规则；不清理 CP-007 存量。
- residual_risk: CP-007 未自动扫描，新代码 UTF-8 靠契约与测试约束；三平台实测由用户执行。
