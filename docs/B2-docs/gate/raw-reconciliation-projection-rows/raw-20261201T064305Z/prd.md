# PRD — I-20261201T064305Z-A

## Goal

消除 raw 对账中 phase_state/canonical 表行的假漂移，保留真 open/closed 分歧检出。

## 实现方案

1. raw_reconciliation.py 增 `_PHASE_STATE_ROW`/`_CANONICAL_ROW` 正则，`_body` 用 `_PROJECTION_PLACEHOLDER` 统一替换 updated/phase_state/canonical。
2. 反转 test-updated-row-reconciliation.py 旧断言；新增 test-raw-reconciliation-projection-rows.py。

## Dev-Loop Handoff

- 改动：raw_reconciliation.py、两个测试文件。
- RED：phase_state/canonical 分叉 + reconcile content_diverged。
- GREEN：AT-001/002/003 通过；既有 test-updated-row 反转后全绿。
- 验收见 `verification/pre-tests.md`。