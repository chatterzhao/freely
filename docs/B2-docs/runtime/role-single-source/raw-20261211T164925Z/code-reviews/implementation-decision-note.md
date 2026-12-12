# Implementation Decision Note — I-20261211T164925Z-A
- issue_id: I-20261211T164925Z-A
- issue_path: docs/B2-docs/runtime/role-single-source/raw-20261211T164925Z/issues/I-20261211T164925Z-A.md
- verdict: pass
## 决策
运行时角色真源已由 144856Z 统一；本 raw 只补守卫测试 + init-only 语义澄清，不改运行时解析。
## 理由
实测运行时命令均不调用 origin 推导，init 推导不覆盖显式配置；缺的是防回归守卫与语义明示，故最小修复。
## 边界
不改门禁；不改运行时角色解析。
