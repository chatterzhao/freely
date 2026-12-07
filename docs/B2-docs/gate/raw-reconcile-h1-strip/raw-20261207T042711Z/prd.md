# PRD — I-20261207T042711Z-A

## Goal

让 raw_reconciliation 与 platform_body 用同一套 H1 strip 规则，消除 feedback 本地 body 的永久漂移。

## 实现方案

1. raw_reconciliation.py 内联 `_strip_local_h1`，`_body` 调用。
2. 新增 test-raw-reconcile-h1-strip.py。

## Dev-Loop Handoff

- 改动：raw_reconciliation.py、新增测试。
- RED：fingerprint 分叉。
- GREEN：AT-001/AT-002 通过。
- 验收见 `verification/pre-tests.md`。