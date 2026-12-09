---
issue_id: I-20261209T065642Z-A
issue_path: docs/B2-docs/config/platform-roles/raw-20261209T065642Z/issues/I-20261209T065642Z-A.md
phase_state: in_dev
---

- issue_id: I-20261209T065642Z-A

## Implementation Decision Note

- decision: 按 origin 推导 PRIMARY、其余配置 INTAKE；example 补齐角色规则；init-toml 以模板为底稿。
- why_this: origin 是用户选择的可联网权威仓；注释与生成逻辑双份维护是漂移根因。
- alternatives_considered: 只改文档（代码仍不推导）；写死 github（违背用户选择）。均否决。
- boundary_non_goals: 不改 platform_roles.py 语义；不自动配置 CI。
- residual_risk: 用户已有显式角色配置时 init 不覆盖（尊重用户选择）。
