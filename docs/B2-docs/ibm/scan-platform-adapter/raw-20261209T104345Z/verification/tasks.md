# Tasks: I-20261209T104345Z-A

- [x] T1 `platform-adapter.py` 三处 record 构造补 labels + `issue_label_names` 规范化
- [x] T2 `task-lifecycle-scan.py` 新增 `filter_open_issues_by_label`，贯通 `get_platform_open_issues` / `scan` / CLI `--label`
- [x] T3 单测 `test-scan-label-filter.py`（AT-001..004），RED→GREEN
