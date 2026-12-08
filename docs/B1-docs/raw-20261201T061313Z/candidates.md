---
candidate_id: C-20261201T061313Z-A
status: promoted
source_raw: raw-20261201T061313Z
created_at: 2026-12-01
milestone: M-20261201T061313Z-A
---
## C-20261201T061313Z-A: 平台配置漂移 fail-closed
- candidate_format_version: v2
- title: close/reconcile 报告 git remotes 未配置平台
- status: promoted
- design_verdict: 实现不完整
- anchor_refs: IKZA3X 原文；guarded_pr_update 既有漂移检测
- decision_reason: 少配一个平台就永远不 close/不检查，platform_state 自我认证。
- next_action: RED→dev→GREEN→PR。
- revisit_trigger: configured_platforms 语义变更。
- non_goals: 不自动补齐配置；不改 capability roles；不改平台适配器其它入口。
- acceptance_criteria: [AC-1: 未配置但远端存在的平台记 degraded 且 ok=false, AC-2: 已配置平台行为不变]
- promotion_gate: self-review pass
- open_questions: []
- acceptance_reviews: [{round: 1, reviewer: self-review, mode: inline, verdict: pass, summary: 复用既有检测原语，改动最小}]
- promoted_issue_id: I-20261201T061313Z-A
- promoted_issue_path: docs/B2-docs/platform/platform-handler-probe/raw-20261201T061313Z/issues/I-20261201T061313Z-A.md
- milestone: M-20261201T061313Z-A
- session_refs: [{tool: codebuddy, session_id: current, jsonl_path: unavailable://session-api, role: worker}]
