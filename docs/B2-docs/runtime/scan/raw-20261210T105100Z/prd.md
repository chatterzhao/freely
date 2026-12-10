# PRD: task-source-scan 去重 platform-open 项并纠正 station 路由

- issue_id: I-20261210T105100Z-A

## Goal

让 `freely task-source-scan` 对「platform OPEN 且本地无 docs」的 raw issue 只产出一次，且 station 正确归为 `B1_proposed`（未开始），不再误标为 `收口`。

## 实现方案

1. `_detect_station`：`1c_platform_only` 与 `1a_fresh`/`1b_reopen` 同归 `B1_proposed`。
2. 1c 循环改用 `all_keys` 成员判定去重，消除与主循环 `1a_fresh` 的双报。
3. 补 scan 单测断言去重与路由。

## Dev-Loop Handoff

- 目标分支：`fix/raw-20261210T105100Z-scan-platform-dedup`
- 测试：`docs/system/workspace/scripts/tests/test-freely-task-source-scan.py`（RED 先证双报，GREEN 后证去重+路由）
- 关键命令：`python3 docs/system/workspace/scripts/runtime/task-lifecycle-scan.py --project /workspace/codespace/freely`