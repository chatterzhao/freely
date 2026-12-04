# Tasks — raw-20261204T124211Z

- [ ] T1 `_local_record()` 改用 `issue_create_contract.platform_body()` 生成正文观测（I-A）
- [ ] T2 `raw_reconciliation` 暴露内联注释提取函数，`_comments()` 复用（I-A）
- [ ] T3 gate 显式把原始 markdown 的内联注释传入 `comments`（I-A）
- [ ] T4 `pull_raw_issue()` 写入前把平台派生文本归一为 `\n`（I-B）
- [ ] T5 扩展 `test-raw-issue-pull-parity.py` 覆盖 AT-101..AT-104 / AT-201 / AT-202
- [ ] T6 在测试工位执行 `bin/test-all --ci` 采集 AT-301
- [ ] T7 独立评审 → PR → merge → wt-close
