---
candidate_id: C-20261207T035240Z-A
status: promoted
source_raw: raw-20261207T035240Z
created_at: 2026-12-07
milestone: M-20261207T035240Z-A
---

## C-20261207T035240Z-A: pre-commit 在 merge 完成时跳过 pretests-gate

- candidate_format_version: v2
- title: fix/feature 非 primary worktree 段加 MERGE_HEAD 守卫，merge 完成提交不跑 pretests-gate --staged-only
- status: promoted
- design_verdict: 实现未完成
- anchor_refs: pre-commit.sh:359-372（无条件 pretests-gate）；pre-commit.sh:243,303（既有 MERGE_HEAD 用法）
- decision_reason: 对齐既有 MERGE_HEAD 分支，最小且不削弱正常提交门禁。
- next_action: B2 物化 I-20261207T035240Z-A：pre-commit.sh 加 MERGE_HEAD 守卫；新增回归测试；RED→dev→GREEN。
- revisit_trigger: 若需更细作用域（merge-base diff），另开 issue 用 Option B。
- acceptance_criteria:
  - merge 完成提交（MERGE_HEAD 存在）不跑 pretests-gate。
  - 非 merge 提交仍跑 pretests-gate。
  - 回归测试 RED 红、修复后绿。
- promotion_gate: 守卫 + 测试通过；正常提交门禁不削弱。
- open_questions: []
- acceptance_reviews:
  - reviewer: self-dogfood-reviewer
    mode: plan-subagent
    summary: 复核 MERGE_HEAD 既有用法与 missing fix/feature 分支，确认实现未完成、Option A 最小。
    verdict: pass
- promoted_issue_id: I-20261207T035240Z-A
- promoted_issue_path: docs/B2-docs/gate/pretests-gate-merge-scope/raw-20261207T035240Z/issues/I-20261207T035240Z-A.md
- milestone: M-20261207T035240Z-A
- session_refs: []