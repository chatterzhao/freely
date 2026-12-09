---
candidate_id: C-20261104T080236Z-A
status: promoted
source_raw: raw-20261104T080236Z
created_at: 2026-11-04
milestone: M-20261104T080236Z-A
---
## C-20261104T080236Z-A: doc schema 真源
- candidate_format_version: v2
- title: contracts/doc-schema + gate 加载 + docs validate
- milestone: M-20261104T080236Z-A
- status: promoted
- promoted_issue_id: I-20261104T080236Z-A
- promoted_issue_path: docs/B2-docs/tooling/doc-schema/raw-20261104T080236Z/issues/I-20261104T080236Z-A.md
- design_verdict: 实现未完成
- anchor_refs: IKSWCF, pretests-gate:71-111, B2 SKILL.md:393
- decision_reason: 枚举复制在 gate/skill/LAWS/模板/测试，无权威且漂移不可检测。
- next_action: RED→dev→GREEN→PR→merge。
- revisit_trigger: pre-tests 字段或枚举变更。
- non_goals: 不一次性迁移 658 份历史文档；不把 skill 表全部自动生成（保留后续迭代）。
- acceptance_criteria:
  - AC-1: pre-tests.yaml 存在且 gate 从它加载枚举。
  - AC-2: freely docs validate 能批量输出通过/失败清单。
  - AC-3: 契约测试通过。
- promotion_gate: self-review pass。
- open_questions: []
- acceptance_reviews:
  - round: 1
    reviewer: self-review
    mode: inline
    verdict: pass
    summary: 真源落地且 gate 不再复制常量；基线不阻塞。
- session_refs:
  - tool: codebuddy
  - session_id: current
