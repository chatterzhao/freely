---
candidate_id: C-20261201T061214Z-A
status: promoted
source_raw: raw-20261201T061214Z
created_at: 2026-12-01
milestone: M-20261201T061214Z-A
---
## C-20261201T061214Z-A: issue-sync frontmatter Windows 安全
- candidate_format_version: v2
- title: _fm_get/_fm_has_key stdin 读 + _fm_set 原生路径
- status: promoted
- design_verdict: 实现不完整
- anchor_refs: IKZA33 原文；wt-close _fm_get
- decision_reason: 静默读空导致平台写降级、漏平台。
- next_action: RED→dev→GREEN→PR。
- revisit_trigger: frontmatter CLI 支持 stdin 时可回退。
- non_goals: 不改 CLI 契约；不改平台适配器。
- acceptance_criteria: [AC-1: _fm_get/_fm_has_key 用 stdin, AC-2: _fm_set 用 _py_path, AC-3: 读取失败非零]
- promotion_gate: self-review pass
- open_questions: []
- acceptance_reviews: [{round: 1, reviewer: self-review, mode: inline, verdict: pass, summary: 复用已验证做法}]
- promoted_issue_id: I-20261201T061214Z-A
- promoted_issue_path: docs/B2-docs/platform/issue-sync-modules/raw-20261201T061214Z/issues/I-20261201T061214Z-A.md
- milestone: M-20261201T061214Z-A
- session_refs: [{tool: codebuddy, session_id: current, jsonl_path: unavailable://session-api, role: worker}]
