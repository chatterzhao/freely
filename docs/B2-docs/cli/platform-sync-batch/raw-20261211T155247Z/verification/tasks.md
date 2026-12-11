# Tasks — I-20261211T155247Z-A

## T-001: 补齐 3 份 dropped raw 的 B1 §0 证据 token
- status: completed
- target: docs/B1-docs/raw-{20260725T072209Z,20260807T120649Z,20261103T063348Z}/brainstorms.md
- detail: 在 §0 增加外部锚点 URL 与证伪结论，使 `raw_closeout_gate.py` 的证据判据命中。

## T-002: 固化 RED/GREEN 单元契约测试
- status: completed
- target: docs/system/workspace/scripts/tests/unit/test-platform-sync-closeout-evidence.py
- detail: baseline HEAD 内容 FAIL 3/3，修复后 worktree PASS 3/3。

## T-003: 提交并走 guarded PR 持久化到 develop
- status: pending
- detail: commit → pr-create-guarded → pr-review-guarded → pr-merge-guarded。

## T-004: 对齐双平台副本并收口
- status: pending
- detail: issue-sync close ×3 → scan 验证 platform_close 清零 → wt-close。
