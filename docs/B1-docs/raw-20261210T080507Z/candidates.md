# Candidates

## C-20261210T080507Z-A: dedicated helper 对齐 post-checkout 语义

- candidate_format_version: v2
- title: 补齐 freely_wt_existing_dedicated_for_branch 定义并清晰拒绝 develop 手提交
- status: promoted
- decision_reason: pre-commit 调用未定义 helper 导致晦涩报错，设计中指向宪法的清晰拒绝信息不可达
- next_action: 补 helper + 单测
- revisit_trigger: N/A
- acceptance_criteria:
  - worktree-common.sh 定义 freely_wt_existing_dedicated_for_branch
  - 对 primary worktree 检出的分支返回空；对 dedicated worktree 返回路径
  - pre-commit 在 develop 手提交时输出宪法指引；guarded merge handshake 仍放行
- promotion_gate: B1 判定继续，无覆盖者
- open_questions: []
- design_verdict: 实现不完整（函数名遗漏定义）
- anchor_refs:
  - docs/system/workspace/hooks/pre-commit.sh:450
  - docs/system/workspace/hooks/post-checkout.sh:61
  - docs/system/workspace/scripts/worktree/worktree-common.sh:126
- promoted_issue_id: I-20261210T080507Z-A
- promoted_issue_path: docs/B2-docs/hooks/protected-branch/raw-20261210T080507Z/issues/I-20261210T080507Z-A.md
- milestone: M-20261210T080507Z-A
- session_refs: []
