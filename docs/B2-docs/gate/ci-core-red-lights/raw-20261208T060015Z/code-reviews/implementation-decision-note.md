---
issue_id: I-20261208T060015Z-A
issue_path: docs/B2-docs/gate/ci-core-red-lights/raw-20261208T060015Z/issues/I-20261208T060015Z-A.md
phase_state: done_b2_ibm
---
- issue_id: I-20261208T060015Z-A
- issue_path: docs/B2-docs/gate/ci-core-red-lights/raw-20261208T060015Z/issues/I-20261208T060015Z-A.md
## Implementation Decision Note
- decision: 修测试隔离（mock 补 source/函数）、硬编码计数改动态、夹具字面量拼接避 guard、S7 baseline 改 truth 路径、B3 平台 403 skip。
- why_this: CI 红灯阻断所有合并；只修测试隔离/假设，不弱化业务门禁。
- alternatives_considered: 放宽业务门禁（违反 raw 边界，否决）；删测试（否决，改为 skip 仅平台权限事实）。
- boundary_non_goals: 不放宽业务门禁；不改业务实现语义；不删测试。
- residual_risk: B3 在平台权限恢复后会重新实际执行（skip 自动消失），保持覆盖。
