---
candidate_id: C-20261209T084620Z-A
status: promoted
source_raw: raw-20261209T084620Z
created_at: 2026-12-09
milestone: M-20261209T084620Z-A
---

## C-20261209T084620Z-A: doc_schema 解析 YAML 块序列

- candidate_format_version: v2
- title: doc_schema 解析 YAML 块序列
- status: promoted
- design_verdict: 实现偏差
- anchor_refs: contracts/doc-schema/pre-tests.yaml 块序列原文；pretests-gate ADEQUACY_REQUIRED_FIELDS 从 schema 派生；test-doc-schema.py AT001..004
- decision_reason: 解析器空值 key 初始化空列表即可让后续 `- item` 追加；行内数组分支保持不变，单点修复可单测。
- next_action: B2 物化 → dev 修复 + 单测 → test → pr → merge
- revisit_trigger: N/A
- acceptance_criteria:
  - 4 个块序列键解析为列表（required_sections 4 项 / adequacy_required_fields 3 项 / adequacy_hint_fields 2 项 / not_applicable_reasons 5 项）
  - 行内数组键解析结果不变
  - pretests-gate --require-adequacy 对有/无 adequacy 字段分别正确返回 0 / evidence_plan_missing
  - test-doc-schema.py 原 4 用例不回归 + 新增块序列断言
- promotion_gate: 解析器单测 + pretests-gate 行为单测全绿
- open_questions: []
- acceptance_reviews:
  - reviewer: self-b1
  - mode: plan-subagent
  - summary: 根因（空值写 str 导致 block seq 丢弃）与 trampoline 消费链确认；方案最小
  - verdict: pass
- promoted_issue_id: I-20261209T084620Z-A
- promoted_issue_path: docs/B2-docs/quality/doc-schema/raw-20261209T084620Z/issues/I-20261209T084620Z-A.md
- milestone: M-20261209T084620Z-A
- session_refs: []
