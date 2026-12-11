# Tasks: milestone 确定性收口 + detector 模型修复 + 门禁接线

- issue_id: I-20261210T050048Z-A

- [x] A1 写 RED 测试 `test-milestone-closeout-governance.py`（AT-001/002/003），确认未实现时全 RED
- [x] A2 修 `governance-check` 队列对齐 detector（frontmatter 真源 + 有效队列模型）
- [x] A3 实现 `milestone_close.py` + `bin/milestone-close` + `freely milestone-close` 分发
- [x] A4 把队列对齐检查接入 `governance-merge-gate`
- [x] A5 跑 GREEN 并记录 at001/at002/at003 证据；用真实仓库收口 M-20261209T080840Z-A
- [x] A6 交叉验证：历史 133/40 队列写法不再新增 FAIL；cross-platform gate 通过
