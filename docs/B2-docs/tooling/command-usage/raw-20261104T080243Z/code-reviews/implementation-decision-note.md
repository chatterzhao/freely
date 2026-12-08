---
issue_id: I-20261104T080243Z-A
issue_path: docs/B2-docs/tooling/command-usage/raw-20261104T080243Z/issues/I-20261104T080243Z-A.md
phase_state: done_b2_ibm
---
- issue_id: I-20261104T080243Z-A
- issue_path: docs/B2-docs/tooling/command-usage/raw-20261104T080243Z/issues/I-20261104T080243Z-A.md
## Implementation Decision Note
- decision: 清理已知矛盾并建立基线检查器。
- why_this: 7 面互相矛盾，agent 按旧文档执行直接失败。
- alternatives_considered: 一次性全量生成（块过大）；只改 AGENTS.md（其余仍漂移）。
- boundary_non_goals: 不改命令实现；不一次性重写 7 面生成链。
- residual_risk: 仅覆盖 4 类已知 stale 模式，后续需扩展。
