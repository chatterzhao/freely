# PRD: checkpoint-guard 回归测试修复

## Goal

恢复 `test-checkpoint-guard` 的可执行性，使 raw-20261130T135652Z 的
“空数组不得触发 bad substitution，修复后同一测试必须 GREEN”重新可验证，
并让该回归进入 `bin/test-all` 的常规 CORE 验证。

## 背景

- `checkpoint-guard` 生产逻辑已在 `08aa12057` 按 issue 要求修复。
- `b678b8204` 把 `FAIL_ON_REQUIRED` 默认改为 1，mixed 场景返回 2。
- `test-checkpoint-guard:32` 仍直接做 command substitution，`set -e` 让测试提前退出。
- `bin/test-all` CORE 未包含该测试，RED 不可见。

## 实现方案

1. `test-checkpoint-guard`：
   - 捕获 mixed 场景 rc 并断言 2；
   - 断言 `checkpoint_required: yes` 与 `mixed_control_and_product_planes`；
   - 对 clean/mixed 输出断言不含 `bad substitution`；
   - 保留 staged-only mixed rc=2。
2. `bin/test-all`：CORE 加入 `test-checkpoint-guard`。

## 非目标

- 不改变 `checkpoint-guard` 的阈值、默认退出码或 pre-commit 契约。
- 不修改 `.githooks/`。
- 不新增 gate 判据。

## Dev-Loop Handoff

- 先跑 RED：`bash docs/system/workspace/scripts/tests/test-checkpoint-guard`，确认 rc=2 且无 `[PASS]`。
- 按 T-001/T-002 修改。
- 跑 GREEN：同一命令 rc=0 且输出 `[PASS]`；再跑 `grep -n '^  test-checkpoint-guard$' bin/test-all`。
- 证据写入 `verification/test-evidence/`。