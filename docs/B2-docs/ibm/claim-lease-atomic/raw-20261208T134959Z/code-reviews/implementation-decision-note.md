---
issue_id: I-20261208T134959Z-A
issue_path: docs/B2-docs/ibm/claim-lease-atomic/raw-20261208T134959Z/issues/I-20261208T134959Z-A.md
phase_state: done_b2_ibm
---
- issue_id: I-20261208T134959Z-A
- issue_path: docs/B2-docs/ibm/claim-lease-atomic/raw-20261208T134959Z/issues/I-20261208T134959Z-A.md
## Implementation Decision Note
- decision: claim 记录加 harness/heartbeat_at/lease_expires_at；claim_is_expired 判 TTL；决策链对过期 foreign claim 审计 takeover 后放行，未过期仍拒绝，同会话 live claim resume。
- why_this: 共享 session_id 的多会话无法区分，崩溃后 claim 永久锁死；最小改动复用现有 claim 文件与决策链。
- alternatives_considered: git ref CAS（open question，hook 限制，否决）；中心化 claim 服务（违背无中心约定，否决）。
- boundary_non_goals: refs/freely/* CAS、平台 comment 可见性、心跳守护进程——open questions，后续 lane。
- residual_risk: TTL 默认 60 分钟；心跳不自动刷新，长会话需显式 renew（后续）。
