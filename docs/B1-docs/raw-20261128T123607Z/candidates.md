---
candidate_id: C-20261128T123607Z-A
status: promoted
source_raw: raw-20261128T123607Z
created_at: 2026-11-28
milestone: M-20261128T123607Z-A
---
## C-20261128T123607Z-A: 批次② bin 投影迁移
- candidate_format_version: v2
- title: 5 个入口实现迁 scripts + registry 瘦身
- milestone: M-20261128T123607Z-A
- status: promoted
- promoted_issue_id: I-20261128T123607Z-A
- promoted_issue_path: docs/B2-docs/tooling/impl-in-bin-batch2/raw-20261128T123607Z/issues/I-20261128T123607Z-A.md
- design_verdict: 实现未完成
- anchor_refs: IKYOXS, bin-projections.yaml, check-bin-projection
- decision_reason: bin/ 承载业务逻辑，投影层契约不成立。
- next_action: RED→dev→GREEN→PR→merge。
- revisit_trigger: 新入口或阈值变更。
- non_goals: 不改 dispatcher；不夹带批次③；不放宽 lint。
- acceptance_criteria:
  - AC-1: 5 个 bin 入口 ≤8 行且 exec 到 scripts 真源。
  - AC-2: registry 删除 5 条目，check-bin-projection 全绿。
  - AC-3: 契约测试通过。
- promotion_gate: self-review pass。
- open_questions: []
- acceptance_reviews:
  - round: 1
    reviewer: self-review
    mode: inline
    verdict: pass
    summary: 直接消除 5 条债务，不改门禁。
- session_refs:
  - tool: codebuddy
  - session_id: current
