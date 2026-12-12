# Candidates

## C-20261211T071653Z-A: tree 级等价回退

- candidate_format_version: v2
- title: wt-close 追加 merge 提交的 tree 等价判定
- status: promoted
- decision_reason: tree 完全相同的 merge 提交被 git cherry 判 NOT-EQUIV，阻塞零损失收口。
- next_action: B2 物化 I-* → RED → 实现 → GREEN → PR 生命周期
- revisit_trigger: 若 git cherry 能覆盖 merge 提交，需重审。
- acceptance_criteria:
  - classify() 输出 target_tree/branch_tree/tree_equivalent
  - tree 相等时所有追加提交 equivalent_in_develop=True、allow_discard=True
  - tree 不等时仍阻断丢弃
  - 临时 git 仓库回归测试 2/2 OK
- promotion_gate: B1 判定继续；复现实证；无覆盖者。
- design_verdict: bug（判定口径过窄）
- anchor_refs:
  - docs/system/workspace/scripts/worktree/postmerge_commit_guard.py
  - https://github.com/chatterzhao/freely/issues/5385
- promoted_issue_id: I-20261211T071653Z-A
- promoted_issue_path: docs/B2-docs/worktree/postmerge-tree-equivalence/raw-20261211T071653Z/issues/I-20261211T071653Z-A.md
- milestone: M-20261211T071653Z-A
- session_refs: []
