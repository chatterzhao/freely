# PRD: platform-adapter search-all 健壮性修复
## Goal
恢复 B0 平台广搜可用性，遵守「平台读取失败记 unknown」契约。
## 实现方案
1. `platform-adapter.py` import 补 `shutil`；
2. `search_all_platform_open_issue`：`found` 非 list → `statuses[platform]='unknown'`；遍历时跳过非 dict 条目。
3. RED 测试覆盖：注入 error dict / 字符串条目，断言不抛异常且记 unknown；正常 dict 结果仍归一化。
## Dev-Loop Handoff
实现文件 `docs/system/workspace/scripts/sync/platform-adapter.py`；测试 `test-platform-adapter-search-all.py`；pre-tests `verification/pre-tests.md`。
