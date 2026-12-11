# Tasks: I-20261210T130200Z-A

- owner_issue: I-20261210T130200Z-A
- milestone: M-20261210T130200Z-A

## Task List

- [x] A1 写 RED 测试 `docs/system/workspace/scripts/tests/test-deploy-skills-acp-dir.py`，提取真实配置解析块，覆盖命中/展开/回退/未知四种情形。
- [x] A2 运行 RED，确认配置解析标记不存在导致失败，证据落盘。
- [x] A3 在 `deploy-skills` 的 `tool_dir()` 前插入配置优先解析块（带固定标记）。
- [x] A4 运行 GREEN：AT-001 全绿。
- [x] A5 运行 `freely check-cross-platform`，证据落盘。
- [x] A6 pre-tests.md 状态回写。
