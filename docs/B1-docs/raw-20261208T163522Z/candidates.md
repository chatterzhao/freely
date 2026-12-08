---
candidate_id: C-20261208T163522Z-A
status: promoted
source_raw: raw-20261208T163522Z
created_at: 2026-12-08
milestone: M-20261208T163522Z-A
---
## C-20261208T163522Z-A: 多平台凭据发现
- candidate_format_version: v2
- title: platform_credentials + freely auth + 配置模板说明
- milestone: M-20261208T163522Z-A
- status: promoted
- promoted_issue_id: I-20261208T163522Z-A
- promoted_issue_path: docs/B2-docs/platform/auth-discovery/raw-20261208T163522Z/issues/I-20261208T163522Z-A.md
- design_verdict: 实现未完成
- anchor_refs: IL05A4, github_credential.py, templates/config.toml.example
- decision_reason: 凭据分散且无就绪检查命令。
- next_action: RED→dev→GREEN→PR→merge。
- revisit_trigger: OAuth 支持或平台清单变更。
- non_goals: 不实现浏览器 OAuth 流程（本轮仅探测与状态报告）；不改 token 存储位置。
- acceptance_criteria:
  - AC-1: 分平台发现 env/credentials.env/keyring，只报来源不报 token。
  - AC-2: freely auth 输出就绪状态；配置模板说明平台范围。
  - AC-3: 契约测试通过。
- promotion_gate: self-review pass。
- open_questions: []
- acceptance_reviews:
  - round: 1
    reviewer: self-review
    mode: inline
    verdict: pass
    summary: 先落地探测与可观测性，OAuth 留后续。
- session_refs:
  - tool: codebuddy
  - session_id: current
