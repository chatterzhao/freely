---
issue_id: I-20261104T080132Z-A
issue_path: docs/B2-docs/runtime/state-atomic/raw-20261104T080132Z/issues/I-20261104T080132Z-A.md
phase_state: done_b2_ibm
---
- issue_id: I-20261104T080132Z-A
- issue_path: docs/B2-docs/runtime/state-atomic/raw-20261104T080132Z/issues/I-20261104T080132Z-A.md
## Implementation Decision Note
- decision: workcell 状态原子写 + 版本/写入者字段 + 读侧 corrupt 判定。
- why_this: 原子写模式已在 write_session_state / _atomic_env 验证，复用风险最低。
- alternatives_considered: SQLite 单写者（影响面过大）；仅 fsync（不解决半写可见性）。
- boundary_non_goals: 全量 env schema 化；SQLite 改造；改既有读取契约。
- residual_risk: 旧状态文件无版本字段，读侧按 unknown 处理但不判 corrupt（兼容）。
