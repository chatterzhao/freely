# Implementation Decision Note — I-20261211T165154Z-A
- issue_id: I-20261211T165154Z-A
- issue_path: docs/B2-docs/platform/adapter-write-roles/raw-20261211T165154Z/issues/I-20261211T165154Z-A.md
- verdict: pass
## 决策
复用 resolve_roles + role_env_with_config 真源；role 模式 create_pr 只 primary；legacy 全平台。
## 理由
API 建 PR 不受 git pushurl 限制，必须在 adapter 层收敛；复用已有真源不引入第二套解析。
## 边界
不改门禁；不改其它写路径（本 raw 聚焦 create_pr）。
