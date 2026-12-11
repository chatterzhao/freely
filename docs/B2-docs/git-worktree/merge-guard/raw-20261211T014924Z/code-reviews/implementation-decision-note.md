---
issue_id: I-20261211T014924Z-A
issue_path: docs/B2-docs/git-worktree/merge-guard/raw-20261211T014924Z/issues/I-20261211T014924Z-A.md
phase_state: done_b2_ibm
---

- issue_id: I-20261211T014924Z-A
- issue_path: docs/B2-docs/git-worktree/merge-guard/raw-20261211T014924Z/issues/I-20261211T014924Z-A.md

## Implementation Decision Note

- decision: 在 `attempt_develop_push_followthrough_if_needed` 的 push 循环前调用 `reconcile_develop_before_push`：逐 remote fetch develop、计算 behind，behind>0 时 `git merge --no-edit <remote>/develop` 对齐后再 push；失败则标记该 remote 失败并给出明确指引。
- why_this: issue 明确要求 push 前重新 fetch/校验 behind。新增函数集中处理，用 `--no-edit` 避免交互挂起；失败信息直指 fetch/对齐而非 governance gate。
- alternatives_considered: B 只 fail-fast 提示改用 --command（能力降级，违背帮助）；C JSON 化交 Python 执行（引入新解析层，与既有 bash 风格不符）。
- boundary_non_goals: 不不改 pre-push hook 判定；不改 issue-sync/gate 顺序；不绕过任何门禁；不引入新依赖。
- residual_risk: reconcile 在受保护 develop 上执行 merge，必须保留 hooks 与门禁；behind 计算依赖 tracking ref，已通过显式 fetch 更新。
