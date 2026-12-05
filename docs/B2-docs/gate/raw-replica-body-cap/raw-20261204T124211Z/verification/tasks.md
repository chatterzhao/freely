# Tasks — raw-20261204T124211Z

- [x] T1 `_local_record()` 改用 `issue_create_contract.platform_body()` 生成正文观测（I-A）
- [x] T2 `raw_reconciliation` 暴露内联注释提取函数，`_comments()` 复用（I-A）
- [x] T3 gate 显式把原始 markdown 的内联注释传入 `comments`（I-A）
- [x] T4 `pull_raw_issue()` 写入前把平台派生文本归一为 `\n`（I-B）
- [x] T5 新增 `test-raw-replica-body-cap.py` 覆盖 AT-101..AT-104 / AT-201 / AT-202，并修正 `test-raw-issue-pull-parity.py` 的平台副本夹具使其走同一投影
- [x] T6 在测试工位执行 `bin/test-all --ci` 采集 AT-301
- [ ] T7 独立评审 → PR → merge → wt-close
- [x] T8 修 `pr-review-guarded::_update_issue_phase_state()` 只翻第一个 I-* 的缺陷，并补 b-I-* brainstorm 与 AT-302 回归
