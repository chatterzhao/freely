---
candidate_id: C-20261208T152157Z-A
status: promoted
source_raw: raw-20261208T152157Z
created_at: 2026-12-08
milestone: M-20261208T152157Z-A
---
## C-20261208T152157Z-A: 专职 merge lane
- candidate_format_version: v2
- title: loop stop_after 配置 + merge lane 发现
- status: promoted
- design_verdict: 实现缺失
- anchor_refs: IL1FQI 原文；wt-adopt-pr
- decision_reason: 多开发者派 merge agent 会抢同一 PR，需 doing 认领与超时接管。
- next_action: RED→dev→GREEN→PR。
- revisit_trigger: wt-adopt-pr 语义变更。
- non_goals: 不放宽 pr-merge 门禁；不重复实现 wt-adopt-pr。
- acceptance_criteria: [AC-1: stop_after 配置读取, AC-2: PR 分类 pickup/skip/takeover_eligible]
- promotion_gate: self-review pass
- open_questions: []
- acceptance_reviews: [{round: 1, reviewer: self-review, mode: inline, verdict: pass, summary: 最小核心，门禁不变}]
- promoted_issue_id: I-20261208T152157Z-A
- promoted_issue_path: docs/B2-docs/worktree-lifecycle/merge-lane/raw-20261208T152157Z/issues/I-20261208T152157Z-A.md
- milestone: M-20261208T152157Z-A
- session_refs: [{tool: codebuddy, session_id: current, jsonl_path: unavailable://session-api, role: worker}]
