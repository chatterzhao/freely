# Implementation Decision Note

- issue_id: I-20261130T135652Z-A
- issue_path: docs/B2-docs/gate/checkpoint-commit-and-multi-worktree-supervision-governance/raw-20261130T135652Z/issues/I-20261130T135652Z-A.md

## Implementation Decision Note

- decision: 不改 checkpoint-guard 生产逻辑；只修 test-checkpoint-guard 的退出码消费，并把测试接入 bin/test-all CORE。
- why_this: 生产代码已在 08aa12057 修掉 `${#arr[@]:-0}`；当前 RED 的根因是测试把 mixed 场景塞进 command substitution，而 b678b8204 已把 `FAIL_ON_REQUIRED` 默认改为 1，rc=2 触发 `set -e`，断言不可达。修测试才能在不放宽门禁的前提下恢复可验证性。
- alternatives_considered: 回退 `FAIL_ON_REQUIRED=0` 可一行变绿但放宽 fail-closed 门禁，违反 b678b8204 契约，拒绝；重写 checkpoint-guard 空数组保护无新失败证据也拒绝。
- boundary_non_goals: 只动 `docs/system/workspace/scripts/tests/test-checkpoint-guard` 与 `bin/test-all`；不动 checkpoint 阈值、pre-commit 调用、其他 gate。
- residual_risk: 未来若再次调整 `FAIL_ON_REQUIRED` 语义，测试需同步；已在 candidate 的 revisit_trigger 记录。