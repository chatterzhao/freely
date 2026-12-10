# Tasks: I-20261210T102705Z-A
- issue_id: I-20261210T102705Z-A
## S1 RED
- [ ] T1 写 tests/test-feedback-relabel.py（3 项断言）并确认全部 RED
## S2 实现
- [ ] T2 新增 scripts/sync/relabel_raw.py：读 replica → severity/kind 收敛校验（fail-closed）→ 写双平台 label + body meta 快照
- [ ] T3 runtime/freely 增加 `feedback relabel` 薄 dispatch + 参数解析（净减不动 monolith 行预算）
## S3 GREEN
- [ ] T4 3 项测试全绿 + 既有 feedback/issue-sync 测试不回归
- [ ] T5 check-runtime-size 通过（净减或持平）；check-cross-platform 通过