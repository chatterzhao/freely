---
candidate_id: C-20261128T123615Z-A
status: promoted
source_raw: raw-20261128T123615Z
created_at: 2026-11-28
milestone: M-20261128T123615Z-A
---
## C-20261128T123615Z-A: 批次③迁移
- candidate_format_version: v2
- title: 4 命令 implementation-in-bin 迁移
- status: promoted
- design_verdict: 实现缺失
- anchor_refs: IKYOXT 原文；批次① 9d378277e
- decision_reason: 收口 implementation-in-bin 债务。
- next_action: RED→dev→GREEN→PR。
- revisit_trigger: projection 机制变更。
- non_goals: 不改命令行为；不迁移已迁移项。
- acceptance_criteria: [AC-1: 4 命令在 scripts/, AC-2: bin/ 为 delegate, AC-3: projection 一致]
- promotion_gate: self-review pass
- open_questions: []
- acceptance_reviews: [{round: 1, reviewer: self-review, mode: inline, verdict: pass, summary: 复用批次①模式}]
- promoted_issue_id: I-20261128T123615Z-A
- promoted_issue_path: docs/B2-docs/worktree-lifecycle/implementation-in-bin/raw-20261128T123615Z/issues/I-20261128T123615Z-A.md
- milestone: M-20261128T123615Z-A
- session_refs: [{tool: codebuddy, session_id: current, jsonl_path: unavailable://session-api, role: worker}]
