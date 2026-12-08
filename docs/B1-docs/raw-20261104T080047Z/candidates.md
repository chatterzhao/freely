---
candidate_id: C-20261104T080047Z-A
status: promoted
source_raw: raw-20261104T080047Z
created_at: 2026-11-04
milestone: M-20261104T080047Z-A
---
## C-20261104T080047Z-A: 单一首跳入口
- candidate_format_version: v2
- title: QUICKSTART + link checker
- milestone: M-20261104T080047Z-A
- status: promoted
- promoted_issue_id: I-20261104T080047Z-A
- promoted_issue_path: docs/B2-docs/docs/entry-doc/raw-20261104T080047Z/issues/I-20261104T080047Z-A.md
- design_verdict: 实现未完成
- anchor_refs: IKSWB5, README.md, AGENTS.md
- decision_reason: 首跳成本高、真源难辨。
- next_action: RED→dev→GREEN→PR→merge。
- revisit_trigger: 入口文档或链接变更。
- non_goals: 不改 README/AGENTS.md 内容；不批量重写能力文档。
- acceptance_criteria:
  - AC-1: QUICKSTART ≤80 行且覆盖四件事。
  - AC-2: 常见任务有 ≤10 行命令序列。
  - AC-3: 链接检查通过。
- promotion_gate: self-review pass。
- open_questions: []
- acceptance_reviews:
  - round: 1
    reviewer: self-review
    mode: inline
    verdict: pass
    summary: 单一入口 + 链接检查，降低首跳成本。
- session_refs:
  - tool: codebuddy
  - session_id: current
