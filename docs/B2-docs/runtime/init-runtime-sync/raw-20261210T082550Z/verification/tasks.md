# Tasks: I-20261210T082550Z-A

- owner_issue: I-20261210T082550Z-A
- milestone: M-20261210T082550Z-A

## Task List

- [ ] A1 写 RED 测试 `docs/system/workspace/scripts/tests/test-init-tooling-sync.py`：断言 cmd_init 无 sync 调用 + 函数未抽取时失败。
- [ ] A2 运行 RED，确认两断言失败（init 未消费 tooling sync），证据落盘。
- [ ] A3 抽取 `sync_project_tooling_from_source` 到 `scripts/runtime/lib/tooling-sync.sh`，`freely` 改为 source，净减行。
- [ ] A4 在 `cmd_init`（非 self-host）调用 `sync_project_tooling_from_source "$SELF_ROOT" "$project"`。
- [ ] A5 运行 GREEN：AT-001/AT-002 全绿。
- [ ] A6 运行 `freely check-cross-platform`，证据落盘；pre-tests.md 状态回写。