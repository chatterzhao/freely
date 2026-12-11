---
issue_id: I-20261211T082251Z-A
issue_path: docs/B2-docs/platform/pr-lifecycle-roles/raw-20261211T082251Z/issues/I-20261211T082251Z-A.md
phase_state: done_b2_ibm
---
- issue_id: I-20261211T082251Z-A
- issue_path: docs/B2-docs/platform/pr-lifecycle-roles/raw-20261211T082251Z/issues/I-20261211T082251Z-A.md
## Implementation Decision Note
- decision: primary 平台名从 config 读、远端从 platform-roles 读；verdict/PR号/close-pr 按角色。
- why_this: 入口仓不参与 PR 生命周期；硬编码导致假阻塞与漏关主仓 PR。
- alternatives_considered: 遍历所有平台关 PR——入口仓无 PR，制造噪音，否决。
- boundary_non_goals: 不放宽 pass verdict 门禁；不改适配层本身。
- residual_risk: config 平台名与 remote 映射需一致。
## Review Verdict
- reviewer: reviewer_01
- verdict: pass
- summary: AT-001 覆盖角色解析与 github-only 兜底门控。
