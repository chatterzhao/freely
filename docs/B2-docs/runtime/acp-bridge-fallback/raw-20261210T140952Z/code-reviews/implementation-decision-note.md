---
issue_id: I-20261210T140952Z-A
issue_path: docs/B2-docs/runtime/acp-bridge-fallback/raw-20261210T140952Z/issues/I-20261210T140952Z-A.md
phase_state: done_b2_ibm
---

- issue_id: I-20261210T140952Z-A
- issue_path: docs/B2-docs/runtime/acp-bridge-fallback/raw-20261210T140952Z/issues/I-20261210T140952Z-A.md

## Implementation Decision Note

- decision: v2 入口缺失时不再 SystemExit，记录 legacy 回退指标并输出可操作诊断，进入同文件 legacy 桥。
- why_this: v2 文件已被 3a3eca930 刻意删除；SDK 可用但入口缺席是受支持状态；同文件已有可工作的 legacy 实现。
- alternatives_considered: 恢复历史 acp_bridge_v2.py（与重构意图相悖）；静默继续（保留不可诊断性）。均否决。
- boundary_non_goals: 不改 SDK 可用且 v2 存在的正常路径；不改显式 FREELY_ACP_LEGACY_FALLBACK=1。
- residual_risk: legacy 桥功能可能弱于 SDK v2，但恢复角色可用性且诊断可见。

## Tech Stack Review
- 依赖: 仅 python3 标准库；无新增依赖。

## Architecture Check
- 落在既有 runtime/acp-bridge 能力域；不引入第二套桥。

## Acceptance Mapping
- AT-001（v2 缺失回退 + 诊断）→ T-001

## Review Verdict
- reviewer: reviewer_01
- verdict: pass
- summary: L0 五问全过；回退分支恢复角色可用性且诊断可见，AT-001 RED→GREEN 证据完整，无 scope creep。
