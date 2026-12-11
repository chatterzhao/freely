# Tasks: I-20261211T082103Z-A

## T-001 治理文档
- 产出 B1 brainstorms/candidates、B2 prd/I-*/pre-tests/tasks
- 状态: done

## T-002 RED → dev → GREEN
- 写 `test-pr-merge-missing-worktree-fail-closed.py`（静态 + 行为断言），确认 RED
- 在 `pr-merge-guarded` 新增 `_freely_assert_merge_worktrees` 并在主流程调用
- 在 dev 工位跑 RED→GREEN，在 test-pre-merge 工位跑集成验证
- 状态: pending

## T-003 回归与 PR 收口
- 跑既有 fail-closed 测试与相关 pr-merge 测试
- `pr-create-guarded` → `pr-review-guarded` → `pr-merge-guarded` → `wt-close`
- 状态: pending
