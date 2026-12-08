# Implementation Decision Note — I-20261201T094858Z-A

- issue_id: I-20261201T094858Z-A

## Implementation Decision Note

- decision: 在 wt-close resolve 成功后，用 `$wt_path` 覆盖 `PROJECT_WORKTREE_PATH` / `ISSUES_DIR`；解析失败保留反推目录名回退。
- why_this: `git worktree list`（_resolve_worktree_path）是工位真实路径唯一真源；反推目录名在带后缀时失真。最小改动让所有下游 Phase 0/1/phase_state 读到真实路径。
- alternatives_considered: (1) 让 freely_wt_dir_name_for_branch 感知后缀——反推不可能总是命中真实路径；(2) 各 Phase 自行重新解析——重复真源易漂移。
- boundary_non_goals: 不改 force/platform-only 回退；不改反推函数本体。
- residual_risk: 若 resolve 失败但 force 未给，仍会因无 worktree 退出（既有语义）。
- verdict: pass
