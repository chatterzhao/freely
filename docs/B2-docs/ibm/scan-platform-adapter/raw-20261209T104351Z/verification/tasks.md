# Tasks: I-20261209T104351Z-A

- [x] T1 新增 `platform_issue_raw_key(title)`（[RAW-*]→key / [I-*]→None / title-only 回退）
- [x] T2 `_build_raw_key_index` 与 3 处 `title+body` 调用改用 `platform_issue_raw_key`
- [x] T3 单测 `test-scan-title-only-raw-key.py`（AT-001..005），RED→GREEN
