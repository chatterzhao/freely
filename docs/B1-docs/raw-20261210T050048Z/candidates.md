---
candidate_id: C-20261210T050048Z-A
status: promoted
source_raw: raw-20261210T050048Z
created_at: 2026-12-10
milestone: M-20261210T050048Z-A
---

## C-20261210T050048Z-A: milestone 确定性收口 + detector 模型修复 + 门禁接线

- candidate_format_version: v2
- title: 提供 freely milestone-close 并让 milestone 队列对齐检查成为强制门禁
- status: promoted
- design_verdict: 实现未完成 + 设计不完整（与 brainstorms.md §0 判定一致）
- anchor_refs:
  - docs/system/workspace/scripts/quality/governance-check:274（phase_state 只读正文 `- ` 行，不读 frontmatter）
  - docs/system/workspace/scripts/quality/governance-check:220-292（队列模型：要求 issue 只出现在一个队列，与 133 项历史惯例冲突）
  - docs/system/workspace/scripts/runtime/freely:17618/17654（唯一队列读/解析，无写入方）
  - docs/system/workspace/hooks/README.md:41（声明 governance-check post-merge audit，但无 hook/CI 调用）
  - docs/milestones.md M-20261209T080840Z-A（active + phase_state: completed + 无 completed_issues 实例）
- decision_reason: 先定义并修复判据模型（兼容历史惯例），再提供确定性收口命令，并把对齐检查接入强制门禁；三者一起才能让「新合并自动收口」与「漂移可阻断」同时成立。
- next_action: 进入 B2 物化 I-* 与 pre-tests；dev 实现 detector 模型修复、milestone-close 命令、门禁接线，并用本实例做 E2E。
- revisit_trigger: 若平台凭证缺失导致无法校验 platform closed，命令须 fail-closed 并记 sync-debt（不得静默跳过）。
- acceptance_criteria:
  - I-* frontmatter `phase_state: completed` 能被 detector 读取（兼容正文回退）。
  - 133 项「committed(status: completed)+completed_issues 并存」与 40 项「仅 completed_issues」不再误报 FAIL。
  - `freely milestone-close <issue-id>` 校验通过后原子回写 committed 条目 `status: completed` + `completed_at` 与 `completed_issues`；校验失败 fail-closed。
  - 故意制造漂移时，`governance-merge-gate` 能阻断。
  - 本实例 M-20261209T080840Z-A 被正确收口。
- promotion_gate: B1 判据模型与 §0 一致；RED-GREEN 测试可锁定三项改动；平台 #5252 明确为下游数据校准，不重叠。
- open_questions:
  - 平台 #5252（全量校准历史状态）与本 raw 部分覆盖 → 治理动作：comment 交叉引用 + 依赖排序，保留两个 issue；本 raw 只做能力与本实例，不做全量迁移。
- acceptance_reviews:
  - reviewer: reviewer_01
  - mode: plan-subagent
  - summary: B0 判定「实现未完成 + 设计不完整」有四处代码/文档锚点支撑；门禁接线前先修判据模型的顺序正确；与 #5252 部分覆盖已拆边界。
  - verdict: pass
- promoted_issue_id: I-20261210T050048Z-A
- promoted_issue_path: docs/B2-docs/ibm/milestone-closeout-governance/raw-20261210T050048Z/issues/I-20261210T050048Z-A.md
- milestone: M-20261210T050048Z-A
- session_refs: []
