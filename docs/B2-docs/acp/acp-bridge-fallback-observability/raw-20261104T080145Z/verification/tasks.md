# Tasks: I-20261104T080145Z-A
- owner_issue: I-20261104T080145Z-A

## Task 1 — RED（先于实现）
- 写 test-acp-bridge-impl-id.py / test-acp-bridge-failure-classification.py / test-acp-bridge-fallback-alert.py / test-acp-bridge-contract.py
- 确认 4 条 AT 的 RED 输出符合预期（证明缺陷存在）

## Task 2 — 实现
- acp-bridge.py 入口确定实现并写 acp_impl（session 元数据 + 日志）
- 区分 ImportError（不可用→fallback）与调用期异常（失败→抛错 + 错误码）
- fallback 结构化告警（reason + fallback_to）+ 指标计数
- 双实现契约对齐，差异显式声明

## Task 3 — GREEN
- 跑 4 条 AT 全绿，写回 actual_output 与 evidence_file
- test-gate 绑定当前 HEAD

## Task 4 — 收口
- pr-create-guarded → pr-review-guarded → pr-merge-guarded
- issue-sync batch 关闭双平台副本 → wt-close
