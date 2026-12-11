---
candidate_id: C-20261210T124043Z-A
status: promoted
source_raw: raw-20261210T124043Z
created_at: 2026-12-11
milestone: M-20261210T124043Z-A
---

## C-20261210T124043Z-A: scan 按父 RAW 状态过滤在研 I-* 假任务

- candidate_format_version: v2
- title: task-lifecycle-scan 的 I-* 循环补父关系解析与在研态过滤
- status: promoted
- design_verdict: bug（与 brainstorms.md §0 判定一致）
- anchor_refs:
  - docs/system/workspace/scripts/runtime/task-lifecycle-scan.py:774（linked 未采集 promoted_from）
  - docs/system/workspace/scripts/runtime/task-lifecycle-scan.py:1091-1103（I-* 循环不查父 RAW）
  - docs/system/workspace/skills/freely-doc-B1_IBM-execution/SKILL.md:54（absorbed = 交接而非完成）
- decision_reason: 父 RAW 通过 absorbed 把工作交给 I-* 后，I-* 处于 in_dev 是正常在研；scan 把它当错位会产出假任务甚至诱导提前关单。按父状态过滤即可根除，不改生命周期契约。
- next_action: 进入 B2 物化 I-* 与 pre-tests；dev 采集 promoted_from + 父状态判定，RED→GREEN。
- revisit_trigger: 若 scan 再次把有在研父 RAW 的 I-* 标为 i_non_terminal，或漏报真正孤立的非终态 I-*，重新审视判据。
- acceptance_criteria:
  - 父 RAW phase=absorbed 且 I-* 非终态时，scan 不产出该 I-* 的 2a_non_terminal item。
  - 父 RAW 非终态或有 active worktree 时，同样跳过。
  - 父 RAW 已 dropped 且无在研子项/工位，I-* 仍非终态时，仍上报 2a_non_terminal。
  - 现有 scan 测试全绿，新增父子场景断言 RED→GREEN。
- promotion_gate: 实现 + 新增测试通过（RED→GREEN）。
- open_questions: []
- acceptance_reviews:
  - reviewer: manual
  - mode: manual
  - summary: B0 确认 absorbed 语义与真实反例（I-20261207T072749Z-A）一致，过滤不改门禁。
  - verdict: pass
- promoted_issue_id: I-20261210T124043Z-A
- promoted_issue_path: docs/B2-docs/runtime/scan/raw-20261210T124043Z/issues/I-20261210T124043Z-A.md
- milestone: M-20261210T124043Z-A
- session_refs: []
