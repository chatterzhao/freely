# Candidates

## C-20261210T100818Z-A: 区分 discovery stub 与真实 issue.md，闭合谎报与临时文件泄漏

- candidate_format_version: v2
- title: feedback edit 临时文件生命周期与本地写回提示修复
- status: promoted
- decision_reason: discovery stub 路径被当成真实 issue.md 写回并谎报，且成功路径无清理；属实现偏离已确认设计契约的 bug。
- next_action: B2 物化 I-* → RED 测试 → dev 修复 → GREEN → PR 生命周期
- revisit_trigger: 若发现「不写本地 issue.md」设计被正式推翻，需重审本 candidate。
- acceptance_criteria:
  - 无本地文档时 print 不含「local issue.md body updated」，改为 platform-only 提示
  - discovery stub 在成功与失败路径均被删除（/tmp 无残留）
  - 真实本地文档路径仍写回并打印原提示（回归保护）
  - 补真实断言覆盖 AT-001 第 4 条与临时文件清理
- promotion_gate: B1 判定继续，无覆盖者；不触碰已确认设计非目标。
- open_questions: []
- design_verdict: bug（实现偏离设计契约）
- anchor_refs:
  - docs/B2-docs/command-wrapper/feedback-edit-platform-discovery/raw-20261206T081327Z/prd.md
  - docs/B2-docs/human/feedback/raw-20261125T100958Z/verification/pre-tests.md
  - docs/system/workspace/scripts/runtime/freely:25304-25393
  - bin/check-runtime-size
- promoted_issue_id: I-20261210T100818Z-A
- promoted_issue_path: docs/B2-docs/command/feedback-edit/raw-20261210T100818Z/issues/I-20261210T100818Z-A.md
- milestone: M-20261210T100818Z-A
- session_refs: []
