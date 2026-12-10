---
candidate_id: C-20261210T050124Z-A
status: promoted
source_raw: raw-20261210T050124Z
created_at: 2026-12-10
milestone: M-20261210T050124Z-A
---

## C-20261210T050124Z-A: I-* 模板验收章节使用 pre_tests_path 真源

- candidate_format_version: v2
- title: scaffold_linked 验收章节改用 pre_tests_path，消除不可达相对路径
- status: promoted
- design_verdict: 实现偏差（与 brainstorms.md §0 判定一致）
- anchor_refs:
  - docs/system/workspace/scripts/lifecycle/meta_scaffold.py:167（硬编码 `见 \`verification/pre-tests.md\``）
  - docs/system/workspace/scripts/lifecycle/meta_scaffold.py:114/136/152（已接收并使用 pre_tests_path 于 frontmatter）
- decision_reason: pre_tests_path 已是仓库根相对真源且写入 frontmatter；正文直接复用即可彻底消除不可达相对路径与双源，不引入第二套相对路径推导。
- next_action: 进入 B2 物化 I-* 与 pre-tests；dev 修改 scaffold_linked 正文 + 补 test-meta-scaffold 断言。
- revisit_trigger: 若未来要求批量回填历史 154 份 I-* 文档，另开 issue 评估（不在本次范围）。
- acceptance_criteria:
  - `freely meta scaffold linked --pre-tests-path X` 生成的 I-* 正文 `## 验收` 章节包含 X（仓库根相对路径）。
  - 生成正文不再出现不可达的 `verification/pre-tests.md` 相对写法。
  - `test-meta-scaffold.py` 新增断言并全绿。
- promotion_gate: 修改完成且新增测试断言通过（RED→GREEN）。
- open_questions:
  - 是否批量修历史 154 份文档？本候选明确不回填，仅在 candidate 记录 future trigger。
- acceptance_reviews:
  - reviewer: reviewer_01
  - mode: plan-subagent
  - summary: 确认真源唯一（frontmatter pre_tests_path），正文复用不引入双源；历史文档回填单列后续。
  - verdict: pass
- promoted_issue_id: I-20261210T050124Z-A
- promoted_issue_path: docs/B2-docs/ibm/b2-governance/raw-20261210T050124Z/issues/I-20261210T050124Z-A.md
- milestone: M-20261210T050124Z-A
- session_refs: []