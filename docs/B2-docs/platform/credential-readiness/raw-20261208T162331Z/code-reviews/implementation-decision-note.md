---
issue_id: I-20261208T162331Z-A
issue_path: docs/B2-docs/platform/credential-readiness/raw-20261208T162331Z/issues/I-20261208T162331Z-A.md
phase_state: completed
---

- issue_id: I-20261208T162331Z-A
- issue_path: docs/B2-docs/platform/credential-readiness/raw-20261208T162331Z/issues/I-20261208T162331Z-A.md

# Implementation Decision Note

- decision: 新增 `credential_readiness()`（复用 credentials_doctor 聚合各平台）与 `freely auth <平台>` 只读引导命令。
- why_this: IL05A4 指出多平台凭据分散、无统一就绪入口；本轮先交付可最小验证的聚合与引导，OAuth 浏览器授权留后续。
- alternatives_considered: 实现完整 OAuth（超出最小切片、需浏览器回调）；新建第二套凭据判定（第二真源）。均不采用。
- boundary_non_goals: 不实现 OAuth 浏览器授权；不改凭据查找顺序；不放宽门禁。
- residual_risk: `freely auth` 仅输出引导，不写入凭据；用户仍需按提示手工放置 token（由 credentials-setup 覆盖）。
