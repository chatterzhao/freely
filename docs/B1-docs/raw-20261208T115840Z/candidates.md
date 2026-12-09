---
candidate_id: C-20261208T115840Z-A
status: promoted
source_raw: raw-20261208T115840Z
created_at: 2026-12-08
milestone: M-20261208T115840Z-A
---
## C-20261208T115840Z-A: daemon stop 候选变量回归
- candidate_format_version: v2
- title: 固化 stop_project_runtime 候选 pid 初始化
- status: promoted
- design_verdict: 实现已存在，缺治理
- anchor_refs: IL0YDY 原文；runtime/freely:22224
- decision_reason: 缺回归证据导致旧 issue 长期 open。
- next_action: RED→dev→GREEN→PR。
- revisit_trigger: stop_project_runtime 重写。
- non_goals: 不改 stop 语义。
- acceptance_criteria: [AC-1: 三变量初始化断言全绿, AC-2: 平台 issue 关闭]
- promotion_gate: self-review pass
- open_questions: []
- acceptance_reviews: [{round: 1, reviewer: self-review, mode: inline, verdict: pass, summary: 既有修复，补证据即可}]
- promoted_issue_id: I-20261208T115840Z-A
- promoted_issue_path: docs/B2-docs/runtime/daemon/raw-20261208T115840Z/issues/I-20261208T115840Z-A.md
- milestone: M-20261208T115840Z-A
- session_refs: [{tool: codebuddy, session_id: current, jsonl_path: unavailable://session-api, role: worker}]
