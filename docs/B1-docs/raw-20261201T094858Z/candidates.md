---
candidate_id: C-20261201T094858Z-A
status: promoted
source_raw: raw-20261201T094858Z
created_at: 2026-12-07
milestone: M-20261201T094858Z-A
---

## C-20261201T094858Z-A: wt-close 统一使用真实工位路径

- candidate_format_version: v2
- title: 解析成功后以 $wt_path 作为 PROJECT_WORKTREE_PATH / ISSUES_DIR 真源，并加回归测试
- status: promoted
- design_verdict: 实现偏差
- anchor_refs: wt-close:585（_resolve_worktree_path 真源）；wt-close:566-573（反推覆盖缺陷）；tests/test-wt-close-dryrun-safety.py（抽取块行为测试范式）
- decision_reason: 真实路径已由 git worktree list 解析；只需让下游使用它，回退仅在解析失败时发生，最小且唯一真源。
- next_action: B2 物化 I-20261201T094858Z-A：wt-close 在 resolve 成功后覆盖 PROJECT_WORKTREE_PATH/ISSUES_DIR；新增 test-wt-close-suffixed-worktree-path.py；RED→dev→GREEN。
- revisit_trigger: 若未来工位路径来源再变化，统一回 _resolve_worktree_path。
- acceptance_criteria:
  - 带 `<branch>-<8hex>` 后缀的工位，wt-close 从真实后缀目录读取 raw issue。
  - 解析失败（force/platform-only）仍回退反推目录名。
  - 回归测试 RED 为红、修复后绿。
- promotion_gate: wt-close 路径改动 + 回归测试通过，且不改 force/platform-only 回退语义。
- open_questions: []
- acceptance_reviews:
  - reviewer: self-dogfood-reviewer
    mode: plan-subagent
    summary: 复核两来源冲突与锚点，确认实现偏差、Option A 最小。
    verdict: pass
- promoted_issue_id: I-20261201T094858Z-A
- promoted_issue_path: docs/B2-docs/git-worktree/wt-close-suffixed-path/raw-20261201T094858Z/issues/I-20261201T094858Z-A.md
- milestone: M-20261201T094858Z-A
- session_refs: []
