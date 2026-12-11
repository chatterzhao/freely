---
issue_id: I-20261211T080419Z-A
phase_state: completed
---

# PRD: feedback skipped 状态语义

## 问题
角色模式 feedback 假失败（rc=3）。

## 需求
1. `status=skipped` 记录为角色跳过，不计 `_err_count`。
2. `status=error` 仍计失败。
3. legacy 行为不变。

## 验收
AT-001/AT-002/AT-003 GREEN；check-cross-platform 通过。
