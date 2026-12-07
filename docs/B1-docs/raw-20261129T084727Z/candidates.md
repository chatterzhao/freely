---
candidate_id: C-20261129T084727Z-A
status: promoted
source_raw: raw-20261129T084727Z
created_at: 2026-12-07
milestone: M-20261129T084727Z-A
---

## C-20261129T084727Z-A: 修正 B2 测试阶梯 PRD 引用路径

- candidate_format_version: v2
- title: 三处 B2 reference 改指 canonical prd.md，并加链接路径回归测试
- status: promoted
- design_verdict: 实现偏差
- anchor_refs: issue-materialization-checklist.md:255；prd-quality-bar.md:85；ibm-completion-gate.md:78；docs/B2-docs/ibm/red-green/raw-20260325T033300Z/prd.md
- decision_reason: 能力真源已存在，仅引用路径漂移；改引用到唯一真源 + 回归测试最小且根治，避免复制语义。
- next_action: B2 物化 I-20261129T084727Z-A：三处引用改指 canonical prd.md；新增 test-b2-evidence-ladder-refs.py；RED→dev→GREEN。
- revisit_trigger: 若真源未来移动，回归测试会失败并提醒同步引用。
- acceptance_criteria:
  - 三处引用全部 resolve 到现有 canonical 文档。
  - 目标保留五级 ladder 与 completion/retirement 映射语义。
  - 聚焦测试检查引用的本地 Markdown 路径存在。
- promotion_gate: 引用修复 + 回归测试通过，语义不复制。
- open_questions: []
- acceptance_reviews:
  - reviewer: self-dogfood-reviewer
    mode: plan-subagent
    summary: 复核真源与引用漂移，确认实现偏差、Option A 最小。
    verdict: pass
- promoted_issue_id: I-20261129T084727Z-A
- promoted_issue_path: docs/B2-docs/ibm/b2-evidence-ladder-ref/raw-20261129T084727Z/issues/I-20261129T084727Z-A.md
- milestone: M-20261129T084727Z-A
- session_refs: []