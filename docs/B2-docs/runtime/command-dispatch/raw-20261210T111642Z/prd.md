# PRD — task-scan 命令分派补齐

## Goal
agent 按 usage/文档调用 `freely task-scan --json` 时得到与 `task-source-scan` 一致的 lifecycle-v3 扫描结果，而不是 unknown command。

## 实现方案
1. runtime/freely dispatch 表增加 `task-scan) cmd_task_source_scan "$@" ;;`。
2. 单测 RED→GREEN：断言 dispatch 存在且命令可执行、输出含 scan_version/summary。

## Dev-Loop Handoff
- owner: I-20261210T111642Z-A
- RED: 基线无 task-scan 分派，命令报 unknown command
- GREEN: 命令返回 0 且输出 scan JSON
