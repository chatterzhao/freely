---
candidate_id: C-20261210T112340Z-A
status: promoted
source_raw: raw-20261210T112340Z
created_at: 2026-12-10
milestone: M-20261210T112340Z-A
---

## C-20261210T112340Z-A: 修复 B0 平台广搜崩溃
- candidate_format_version: v2
- title: platform-adapter search-all 恢复 unknown 契约
- status: promoted
- design_verdict: 实现未完成
- anchor_refs: platform-adapter.py:2141 docstring；B1 skill B0 前置
- decision_reason: 契约已定义，仅缺 import 与边界守卫；最小改动恢复 B0 广搜
- next_action: B2 物化 → RED → dev → GREEN → 门禁 PR
- revisit_trigger: 若平台 handler 契约整体重构，重新评估
- acceptance_criteria:
  - search-all 不再抛 AttributeError
  - 平台异常时 platforms[platform]=unknown 且其他平台结果保留
  - 正常 dict 结果仍被正确归一化
- promotion_gate: B0 审计完成，方案确定，scope 限于两处代码 + RED 测试 + 治理文档
- open_questions: []
- acceptance_reviews:
  - reviewer: self-b0-audit
  - mode: structured-self-review
  - summary: 复现两次异常，定位缺 import 与类型守卫；方案最小且不扩散
  - verdict: pass
- promoted_issue_id: I-20261210T112340Z-A
- promoted_issue_path: docs/B2-docs/platform-sync/b0-broad-search/raw-20261210T112340Z/issues/I-20261210T112340Z-A.md
- milestone: M-20261210T112340Z-A
- session_refs: []
