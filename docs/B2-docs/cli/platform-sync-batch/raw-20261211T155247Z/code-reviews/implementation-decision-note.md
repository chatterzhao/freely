---
issue_id: I-20261211T155247Z-A
issue_path: docs/B2-docs/cli/platform-sync-batch/raw-20261211T155247Z/issues/I-20261211T155247Z-A.md
phase_state: in_b2_ibm
---

# Implementation Decision Note — I-20261211T155247Z-A

- issue_id: I-20261211T155247Z-A
- issue_path: docs/B2-docs/cli/platform-sync-batch/raw-20261211T155247Z/issues/I-20261211T155247Z-A.md

## Implementation Decision Note

- decision: 补 B1 §0 证据 token（URL + 证伪结论）而非修改 `raw_closeout_gate.py`；新增单元契约测试固化判据。
- why_this: gate 的判据维度（证据表达）与本轮变更维度一致，缺的是证据本身而非 gate 模式；放宽 gate 会让未来任何无理由关单通过。
- alternatives_considered: 裸关平台（违反关单前置，拒绝）；改 gate 放行（制造第二套事实判定，拒绝）；重开 3 个 dropped raw 重做 B1（结论未变，浪费且冲突，拒绝）。
- boundary_non_goals: 不改 gate、不改运行时、不重开 dropped raw、不动其他 raw 的处置态。
- residual_risk: 平台 API 写入可能部分失败；`issue-sync close` 返回 3 时保留 open 状态并可重试，不会伪写 platform_state=closed。
