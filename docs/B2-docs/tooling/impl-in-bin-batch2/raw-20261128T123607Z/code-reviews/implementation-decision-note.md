---
issue_id: I-20261128T123607Z-A
issue_path: docs/B2-docs/tooling/impl-in-bin-batch2/raw-20261128T123607Z/issues/I-20261128T123607Z-A.md
phase_state: done_b2_ibm
---
- issue_id: I-20261128T123607Z-A
- issue_path: docs/B2-docs/tooling/impl-in-bin-batch2/raw-20261128T123607Z/issues/I-20261128T123607Z-A.md
## Implementation Decision Note
- decision: 5 个入口实现迁 scripts，bin 变薄封装，registry 删条目。
- why_this: bin/ 承载业务逻辑违反投影层契约。
- alternatives_considered: 提高阈值（掩盖债务）；保留实现（继续漂移）。
- boundary_non_goals: 不改 dispatcher；不夹带批次③；不放宽 lint。
- residual_risk: 脚本 shebang 与 Python/Bash 调用方式需保持一致（已逐入口校验）。
