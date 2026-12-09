---
candidate_id: C-20261205T062047Z-A
status: promoted
source_raw: raw-20261205T062047Z
created_at: 2026-12-07
milestone: M-20261205T062047Z-A
---

## C-20261205T062047Z-A: 补齐 raw issue 终态语义与 B1 处置引导

- candidate_format_version: v2
- title: LAWS §2C 与 B1 §0 补 absorbed/dropped 判据、终态不变式与落地顺序
- milestone: M-20261205T062047Z-A
- status: promoted
- promoted_issue_id: I-20261205T062047Z-A
- promoted_issue_path: docs/B2-docs/ibm/issue-lifecycle-disposition-guidance/raw-20261205T062047Z/issues/I-20261205T062047Z-A.md
- design_verdict: 设计不完整
- anchor_refs:
  - docs/LAWS.md:187-201
  - docs/CONSTITUTION.md §11.1/§11.2
  - docs/PROJECT_INTENT.md（委托 LAWS）
  - docs/system/workspace/skills/freely-doc-B1_IBM-execution/SKILL.md §0
- decision_reason: 只补真实缺口，不越界改宪法/意图；doc-only 不是处置态，不能裸关平台。
- next_action: B2 物化 pre-tests，RED 断言文档缺引导，dev 补 prose，GREEN 断言存在。
- revisit_trigger: LAWS 或 B1 SKILL 结构重排。
- non_goals: 不改 CONSTITUTION / PROJECT_INTENT；不改门禁实现。
- acceptance_criteria:
  - AC-1: LAWS §2C prose 定义 absorbed 需 absorbed_into=I-* + completed_at。
  - AC-2: LAWS §2C prose 定义 dropped 需 closeout_note + completed_at。
  - AC-3: LAWS §2C 写明平台关闭要求终态、本地记录须随合并持久化。
  - AC-4: B1 §0 给出继续/absorbed/dropped 三种收束场景与判据，明确 doc-only 不是处置态、不得裸关平台，并写落地顺序。
  - AC-5: CONSTITUTION / PROJECT_INTENT 无改动。
- promotion_gate: self-review pass。
- open_questions: []
- acceptance_reviews:
  - round: 1
    reviewer: self-review
    mode: inline
    verdict: pass
    summary: 缺口真实存在且边界清晰；不改宪法/意图。
- promoted_issue_id: I-20261205T062047Z-A
- promoted_issue_path: docs/B2-docs/ibm/issue-lifecycle-disposition-guidance/raw-20261205T062047Z/issues/I-20261205T062047Z-A.md
- milestone: M-20261205T062047Z-A
- session_refs:
  - tool: codebuddy
  - session_id: current
  - jsonl_path: unavailable://session-api
  - role: worker
