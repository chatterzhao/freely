# Tasks: I-20261208T145938Z-A
- issue_id: I-20261208T145938Z-A
## S1 RED
- [x] T1 写 test-develop-ref-sync-idempotency.py 并确认 3 项 RED
## S2 实现
- [x] T2 pr-create Step 1b 复用 checked-out ff-only 模式
- [x] T3 新增 conflict-marker guard 并接入 pre-commit / reference-transaction
- [x] T4 pr-merge 新增同 raw 重复 merge 幂等保护
## S3 GREEN
- [x] T5 3 项测试全绿 + 既有保护测试不回归
