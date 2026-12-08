---
issue_id: I-20261208T160811Z-A
issue_path: docs/B2-docs/runtime/init-runtime-sync/raw-20261208T160811Z/issues/I-20261208T160811Z-A.md
phase_state: done_b2_ibm
---
- issue_id: I-20261208T160811Z-A
- issue_path: docs/B2-docs/runtime/init-runtime-sync/raw-20261208T160811Z/issues/I-20261208T160811Z-A.md
## Implementation Decision Note
- decision: 同步 bin/scripts/agents 三目录，self-host 短路。
- why_this: 缺运行时目录致身份解析与 doctor 不可用。
- alternatives_considered: 身份解析回退 SELF_ROOT（隐藏配置问题）；只软链（跨平台不稳）。
- boundary_non_goals: 不改身份解析；self-host 不重复拷贝。
- residual_risk: 拷贝整棵 scripts 树有体积成本（一次性）。
