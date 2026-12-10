# Tasks: I-20261210T102705Z-A
- issue_id: I-20261210T102705Z-A
## S1 RED
- [x] T1 写 tests/test-feedback-relabel.py（3 项断言）并确认全部 RED
## S2 实现
- [x] T2 新增 scripts/sync/relabel_raw.py：读 replica → severity/kind 收敛校验（fail-closed）→ 写双平台 label + body meta 快照
- [x] T3 runtime/freely 增加 `feedback relabel` 薄 dispatch + 参数解析（净减不动 monolith 行预算）
## S3 GREEN
- [x] T4 3 项测试全绿 + 既有 feedback/issue-sync 测试不回归
- [x] T5 check-cross-platform 通过；check-runtime-size 仅 +1 行 thin dispatch（pre-existing RED 27309>27166 按预存债务报告）