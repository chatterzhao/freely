---
candidate_id: C-20261104T080251Z-A
status: promoted
source_raw: raw-20261104T080251Z
created_at: 2026-11-04
milestone: M-20261104T080251Z-A
---
## C-20261104T080251Z-A: 命令 manifest 与覆盖率
- candidate_format_version: v2
- title: contracts/commands manifest + freely commands
- milestone: M-20261104T080251Z-A
- status: promoted
- promoted_issue_id: I-20261104T080251Z-A
- promoted_issue_path: docs/B2-docs/tooling/command-manifest/raw-20261104T080251Z/issues/I-20261104T080251Z-A.md
- design_verdict: 实现未完成
- anchor_refs: IKSWCH, contracts/, bin/pr-merge-guarded
- decision_reason: 命令副作用不可审计导致跨命令事故。
- next_action: RED→dev→GREEN→PR→merge。
- revisit_trigger: bin/ 入口或契约字段变更。
- non_goals: 不把 bin/ 全量薄投影重构（超出本轮 scope）；不把 scaffolded 伪装成 audited。
- acceptance_criteria:
  - AC-1: 每个 bin 入口有 manifest（100%）。
  - AC-2: 3 个高危命令有真实副作用声明与 dry-run。
  - AC-3: freely commands --json/--coverage 可用，区分两类覆盖。
  - AC-4: 契约单测通过。
- promotion_gate: self-review pass。
- open_questions: []
- acceptance_reviews:
  - round: 1
    reviewer: self-review
    mode: inline
    verdict: pass
    summary: manifest 覆盖与审计覆盖分离，避免糊弄指标。
- session_refs:
  - tool: codebuddy
  - session_id: current
