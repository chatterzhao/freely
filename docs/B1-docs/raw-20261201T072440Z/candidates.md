---
candidate_id: C-20261201T072440Z-A
status: promoted
source_raw: raw-20261201T072440Z
created_at: 2026-12-06
milestone: M-20261201T072440Z-A
---

## C-20261201T072440Z-A: 忽略 issue-index 生成的 docs/B1-docs/ISSUES.md 缓存

- candidate_format_version: v2
- title: 将 docs/B1-docs/ISSUES.md 纳入生成缓存忽略集合并钉住 clean 检查行为
- status: promoted
- design_verdict: 实现未完成
- anchor_refs: bin/issue-index:2-22（生成物定义）；.gitignore:59（.scan-state 先例）；docs/system/workspace/scripts/worktree/pr-merge-guarded:833-848（clean 检查用 --exclude-standard）
- decision_reason: 「忽略生成缓存」的设计意图已由 .scan-state 先例确立，ISSUES.md 属同类生成物被遗漏；.gitignore 是跟踪边界唯一真相，clean 检查天然消费该边界，最小改动即可消除误阻断并保留真实未提交拦截。
- next_action: B2_IBM 物化 I-20261201T072440Z-A：在 .gitignore 增加 docs/B1-docs/ISSUES.md，补回归测试（生成缓存不阻断 / 真实未提交仍阻断），随后 RED→dev→GREEN。
- revisit_trigger: 若未来出现第二类未忽略的生成物导致同类阻断，再评估是否统一生成物清单来源。
- acceptance_criteria:
  - `.gitignore` 含 `docs/B1-docs/ISSUES.md`，`git check-ignore docs/B1-docs/ISSUES.md` 成功。
  - 生成 ISSUES.md 后 `git ls-files --others --exclude-standard` 不再列出该文件（clean 检查不阻断）。
  - 真实未跟踪的工作文件仍被 clean 检查判定为阻断。
  - 新增回归测试在 RED 阶段为红、修复后转绿。
- promotion_gate: .gitignore 改动 + 回归测试通过，且不改变真实未提交文件阻断语义。
- open_questions: []
- acceptance_reviews:
  - reviewer: self-dogfood-reviewer
    mode: plan-subagent
    summary: 复核广搜结论与锚点，确认 design_verdict=实现未完成 与 §0 一致，方案 D 最小且不放宽门禁。
    verdict: pass
- promoted_issue_id: I-20261201T072440Z-A
- promoted_issue_path: docs/B2-docs/gate/generated-cache-ignore/raw-20261201T072440Z/issues/I-20261201T072440Z-A.md
- milestone: M-20261201T072440Z-A
- session_refs: []
