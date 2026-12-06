# PRD — I-20261129T083825Z-A

## Goal

让 manual review 不消耗 ACP 轮次预算，ACP 超限升级路径保持不变。

## 实现方案

1. `pr-review-guarded`：`_review_round` 递增与 MAX_ROUNDS 检查用 `_acp_available==1` 守卫。
2. 保存 `review-session.env` 用 `_acp_used!=0` 守卫（manual 不写）。
3. 新增 `tests/test-manual-review-round-budget.py`（AT-001 manual 不递增、AT-002 ACP 超限 exit2）。

## Dev-Loop Handoff

- 改动：pr-review-guarded、新增测试脚本。
- RED：AT-001 manual 仍被递增并 exit2。
- GREEN：AT-001 rc0 保持 ROUND；AT-002 rc2。
- 验收见 `verification/pre-tests.md`。
