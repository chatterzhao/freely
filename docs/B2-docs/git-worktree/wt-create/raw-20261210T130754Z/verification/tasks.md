# Tasks: I-20261210T130754Z-A

- owner_issue: I-20261210T130754Z-A
- milestone: M-20261210T130754Z-A

## Task List

- [ ] A1 写 RED 测试 `docs/system/workspace/scripts/tests/test-wt-create-dirty-precheck.py`，从 wt-create 提取带固定标记的预检块，在临时 git 仓库上验证 dirty develop 在认领前退出、干净 develop 放行，并 stub python3 断言零认领调用。
- [ ] A2 运行 RED，确认 `AssertionError: dirty pre-check marker not found in wt-create`，保存证据到 `verification/test-evidence/acceptance-1.log`。
- [ ] A3 在 `docs/system/workspace/scripts/worktree/wt-create` 的 doing 认领块前插入只读 dirty 预检（带固定标记，仅 develop checkout，检查 staged+unstaged，保留 1073 行兜底）。
- [ ] A4 运行 GREEN：AT-001/AT-002 全绿，证据落盘。
- [ ] A5 运行 `freely check-cross-platform`，证据落盘（AT-003）。
- [ ] A6 将 pre-tests.md 全部 `red-green-status` 置 green、`status` 置 pass，填写 actual/evidence 字段。
- [ ] A7 pr-create-guarded → pr-review-guarded → pr-merge-guarded → wt-close。
