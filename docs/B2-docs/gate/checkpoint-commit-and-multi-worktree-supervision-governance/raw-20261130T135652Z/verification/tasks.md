# Tasks: checkpoint-guard 回归测试修复

- issue_id: I-20261130T135652Z-A
- owner_issue: I-20261130T135652Z-A
- source: docs/B1-docs/raw-20261130T135652Z/candidates.md#C-20261130T135652Z-A

## T-001 修 test-checkpoint-guard 的退出码消费

- status: pending
- scope: `docs/system/workspace/scripts/tests/test-checkpoint-guard`
- 内容:
  - 用 `set +e` / `set -e` 捕获 mixed 场景 rc，断言 rc=2。
  - 对 clean/mixed 输出都断言不含 `bad substitution`。
  - 保留 `checkpoint_required: yes` 与 `mixed_control_and_product_planes` 断言。
  - 保留 staged-only mixed rc=2 断言。
- 验收: AT-001 / AT-003
- 依赖: 无

## T-002 接入 test-all CORE

- status: pending
- scope: `bin/test-all`
- 内容: 在 CORE 列表加入 `test-checkpoint-guard`，位置靠近其他 gate 测试。
- 验收: AT-002
- 依赖: T-001

## T-003 RED/GREEN 证据与收口

- status: pending
- scope: `verification/test-evidence/`
- 内容: 记录 RED（修前 rc=2 提前退出）与 GREEN（修后 PASS）日志；更新 issue phase_state `done_b2_ibm → in_dev → completed`。
- 验收: pre-tests 全部 green
- 依赖: T-001, T-002