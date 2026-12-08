---
candidate_id: C-20261208T162331Z-A
status: promoted
source_raw: raw-20261208T162331Z
created_at: 2026-12-08
milestone: M-20261208T162331Z-A
---
## C-20261208T162331Z-A: 凭据就绪与 auth 引导
- candidate_format_version: v2
- title: credential_readiness + freely auth
- status: promoted
- design_verdict: 实现缺失
- anchor_refs: IL05A4 原文；credentials_doctor
- decision_reason: 多平台凭据分散，缺统一就绪入口。
- next_action: RED→dev→GREEN→PR。
- revisit_trigger: 凭据真源变更。
- non_goals: 不实现 OAuth 浏览器授权；不改凭据查找顺序。
- acceptance_criteria: [AC-1: credential_readiness 聚合, AC-2: freely auth 引导输出]
- promotion_gate: self-review pass
- open_questions: []
- acceptance_reviews: [{round: 1, reviewer: self-review, mode: inline, verdict: pass, summary: 最小切片，复用真源}]
- promoted_issue_id: I-20261208T162331Z-A
- promoted_issue_path: docs/B2-docs/platform/credential-readiness/raw-20261208T162331Z/issues/I-20261208T162331Z-A.md
- milestone: M-20261208T162331Z-A
- session_refs: [{tool: codebuddy, session_id: current, jsonl_path: unavailable://session-api, role: worker}]
