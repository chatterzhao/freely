---
candidate_id: C-20261209T032410Z-A
status: promoted
source_raw: raw-20261209T032410Z
created_at: 2026-12-09
milestone: M-20261209T032410Z-A
---

## C-20261209T032410Z-A: 治理文档与能力真源对齐（AGENTS.example / ibm-framework / project-docs）

- candidate_format_version: v2
- title: 治理文档与能力真源对齐（AGENTS.example parity + ibm-framework 物化目录 + project-docs 登记）
- status: promoted
- design_verdict: 实现偏差（文档副本/索引偏离能力真源，无需改设计，只需对齐真源）
- anchor_refs:
  - `docs/LAWS.md` §2C：「物化到 docs/B2-docs/{epic}/{story}/raw-{raw key}/issues/」
  - `docs/system/workspace/scripts/tests/test-example-runtime-parity.py`（AT-003 check_agents：AGENTS.md.example -> AGENTS.md parity）
  - `bin/check-epics-map`（SVG 与 docs/B2-docs/ 目录树对齐）
  - `docs/B2-docs/docs/project-docs/raw-20261208T152050Z/issues/I-20261208T152050Z-A.md`（project-docs 索引立项 owner）
- decision_reason: 根 AGENTS.md 是现状真源，example 滞后 4 处；ibm-framework:149 单行笔误指向 docs/B1-docs/；project-docs 索引落地后未完成登记与相对链接收尾。以「回写真源 + 补强测试断言」一次性对齐，不引入第二套语义。
- next_action: B2 物化 I-20261209T032410Z-A + prd/pre-tests/tasks/code-review
- revisit_trigger: N/A（已 promote）
- acceptance_criteria:
  - `diff docs/system/workspace/AGENTS.md.example AGENTS.md` 无实质漂移（逐字一致，无有意差异）
  - 根 `AGENTS.md` 仓库分层清单无重复 `docs/B2-docs/` 行
  - `docs/system/workspace/ibm-framework.md` 内 I-* 物化目录唯一指向 `docs/B2-docs/`
  - `docs/project-docs/README.md` 内相对链接可解析（不含裸 `bin/`、`docs/system/` 前缀断链）
  - 「能力索引/project-docs」在 AGENTS.md、README.md、CONSTITUTION.md §5 三处分层中可检索到
  - 回归：`test-example-runtime-parity.py --check agents` 与 `test-project-docs.py` 均 GREEN
- promotion_gate: 上述 acceptance 全绿，且 docs-only 变更不触门禁判据（epics-map 对齐、parity 测试补强）
- open_questions: []
- acceptance_reviews:
  - reviewer: dsh-agent
  - mode: subagent
  - summary: 逐文件核对根 AGENTS.md 与 example 的 4 处漂移、ibm-framework:149 笔误、project-docs 断链与缺登记，确认方向为「回写真源」而非改设计，无门禁降级。
  - verdict: pass
- promoted_issue_id: I-20261209T032410Z-A
- promoted_issue_path: docs/B2-docs/docs/entry-doc/raw-20261209T032410Z/issues/I-20261209T032410Z-A.md
- milestone: M-20261209T032410Z-A
- session_refs: []