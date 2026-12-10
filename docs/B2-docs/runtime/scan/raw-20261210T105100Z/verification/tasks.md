# Tasks: task-source-scan 去重 platform-open 项并纠正 station 路由

- issue_id: I-20261210T105100Z-A

- [x] A1 修改 `_detect_station`：`1c_platform_only` 归入 `B1_proposed`
- [x] A2 修改 1c 循环：用 `all_keys` 成员判定去重，消除与 1a_fresh 双报
- [x] A3 新增单测 `test-task-lifecycle-scan-station-routing.py`（AT-001）
- [x] A4 新增集成测试 `test-freely-task-source-scan-dedup.py`（AT-002）
- [x] A5 跑 RED 记录证据（AT-001/AT-002 失败输出）
- [x] A6 跑 GREEN 记录证据（AT-001/AT-002 通过输出）
- [x] A7 更新 milestones.md committed_issues 与 epics-map