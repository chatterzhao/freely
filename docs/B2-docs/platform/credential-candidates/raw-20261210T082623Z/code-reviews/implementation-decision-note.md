---
issue_id: I-20261210T082623Z-A
issue_path: docs/B2-docs/platform/credential-candidates/raw-20261210T082623Z/issues/I-20261210T082623Z-A.md
phase_state: completed
---

# Implementation Decision Note — I-20261210T082623Z-A

- issue_id: I-20261210T082623Z-A
- issue_path: docs/B2-docs/platform/credential-candidates/raw-20261210T082623Z/issues/I-20261210T082623Z-A.md

## Implementation Decision Note
- decision: platform_credentials 调用 freely_user_env.default_credentials_env_candidates()，保留 FREELY_ENV_FILE 与 repo .env 兜底。
- why_this: 候选判定已有唯一真源；复制列表造成 Windows 分叉，复制不是设计决策。
- alternatives_considered: 在 platform_credentials 里补 APPDATA 分支（继续复制，拒绝）；改 auth 使用 platform-adapter（越权，拒绝）。
- boundary_non_goals: 不改查找顺序、不改 token 解析、不输出 token 值。
- residual_risk: 直接 python3 调用需运行时目录在 sys.path；已用显式 sys.path.insert 处理。
