# PRD: review helper definition order
- issue_id: I-20261212T055405Z-A
## Goal
ACP 不可用时 pr-review-guarded 回退人工审查不再因 helper 未定义崩溃。
## 实现方案
1. 把 _write_nonpass_review_doc 定义移到所有调用点之前（helper 区）。
2. 测试 test-review-nonpass-helper-order.py：静态行序 + 动态 source 调用 + 文档写出，7 ok。
3. 不改 review-verdict.sh pass-only 门禁。
## Dev-Loop Handoff
- 改动：pr-review-guarded（移动函数）+ 新测试
- RED→GREEN：调用在定义前 → 7 ok
