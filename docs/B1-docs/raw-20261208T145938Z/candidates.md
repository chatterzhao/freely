---
candidate_id: C-20261208T145938Z-A
status: promoted
source_raw: raw-20261208T145938Z
created_at: 2026-12-08
milestone: M-20261208T145938Z-A
---
# Candidates

## C-20261208T145938Z-A: develop ref 同步根因修复 + 残留冲突标记 fail-closed

- candidate_format_version: v2
- title: 修复 pr-create 改 develop ref 不更新工作区导致的重复 merge 与残留冲突标记
- status: promoted
- design_verdict: bug
- anchor_refs:
  - brainstorms.md §0 门禁源码注释：pr-create-guarded:140-152「controlled sync of the protected ref, only fast-forward is allowed」
  - brainstorms.md §0 既有验收证据：e90bfbaaa / 7295219ad 两个残留冲突标记 cleanup commit
  - brainstorms.md §0 设计约束：LAWS.md:52「main/develop 保持 add/commit 禁止（仅接受 merge）」
- decision_reason: pr-create Step 1b 在 fix 工位用 git update-ref 改共享 develop ref 但不更新主仓工作区，导致 ref/工作区脱节；多会话并发放大，同一 raw 反复 merge 并残留冲突标记。根因在 ref 同步方式，需改为只读基准 + 受控 ff 同步。
- next_action: B2 物化 I-* issue → RED 测试 → 实现 pr-create Step 1b 改为只读 origin/develop 基准 + 残留冲突标记 fail-closed 检测 → GREEN → PR 合并
- revisit_trigger: 若 develop ref/工作区一致性契约变更，或 pr-create Step 1b 已被其他 raw 修复
- acceptance_criteria:
  - pr-create 之后 develop canonical worktree 仍 clean（git status --porcelain 为空）
  - 残留冲突标记（<<<<<<< / >>>>>>> / =======）在 develop 受保护分支提交前 fail-closed 拒绝
  - 同一 raw 分支二次 merge develop 不产生新的重复 merge commit（幂等或拒绝）
  - 补回归测试：模拟 fix 工位 pr-create 后断言 develop 工作区 clean
- promotion_gate: B2 文档齐备 + RED 测试先于实现 + GREEN 全绿
- open_questions: []
- acceptance_reviews:
  - reviewer: self
  - mode: self-review
  - summary: B0 广搜确认根因为 pr-create-guarded:152 git update-ref；平台广搜确认无重复 owner issue（IKSWBR 为部分覆盖、范围不同）
  - verdict: pass
- promoted_issue_id: I-20261208T145938Z-A
- promoted_issue_path: docs/B2-docs/worktree/develop-ref-sync/raw-20261208T145938Z/issues/I-20261208T145938Z-A.md
- milestone: M-20261208T145938Z-A
- session_refs: []
