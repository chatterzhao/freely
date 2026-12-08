# Implementation Decision Note — I-20261104T080305Z-A
- issue_id: I-20261104T080305Z-A
- verdict: pass

## Implementation Decision Note
- decision: 新增通用 docs-migrate.py（dry-run/分批/回滚/scan），复用 doc_schema 单一真源
- why_this: 一次性迁移脚本无法复用，schema 变更成本随实例数线性放大
- alternatives_considered: 每次变更写专用脚本（反设计，被 issue 否定）；只加扫描不加迁移（不满足验收）
- boundary_non_goals: 不绕过 schema gate；不改字段语义；不删历史实例
- residual_risk: 低——dry-run 优先 + 幂等 + 回滚保证安全
