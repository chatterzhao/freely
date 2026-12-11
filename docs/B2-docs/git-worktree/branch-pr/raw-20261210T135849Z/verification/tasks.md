# Tasks: I-20261210T135849Z-A

- owner_issue: I-20261210T135849Z-A
- milestone: M-20261210T135849Z-A

## Task List

- [x] A1 写 RED 测试 `docs/system/workspace/scripts/tests/test-pr-create-flags.py`，从 pr-create-guarded 提取带固定标记的解析块，验证 flag/等号/位置回退/默认值，并确认修复前失败。
- [x] A2 运行 RED，确认统一解析标记不存在导致测试失败，保存证据到 `verification/test-evidence/acceptance-1.log`。
- [x] A3 在 `docs/system/workspace/scripts/worktree/pr-create-guarded` 替换 `:28-30` 为带固定标记的 flag 解析 + 位置参数回退块。
- [x] A4 运行 GREEN：AT-001 全绿，证据落盘。
- [x] A5 运行 `freely check-cross-platform`，证据落盘（AT-002）。
- [x] A6 将 pre-tests.md 全部 `red-green-status` 置 green、`status` 置 pass，填写 actual/evidence 字段。
