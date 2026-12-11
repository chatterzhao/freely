# Candidates

## C-20261210T111642Z-A: task-scan 命令分派补齐

- candidate_format_version: v2
- title: 让 usage 声明的 freely task-scan 可执行
- status: promoted
- decision_reason: usage 声明了 task-scan 但 dispatch 未注册，agent 按文档调用必然失败
- next_action: 增加 dispatch case 委托 cmd_task_source_scan + 单测
- revisit_trigger: N/A（已 promote）
- acceptance_criteria:
  - runtime dispatch 注册 task-scan 命令
  - `freely task-scan --json --project <root>` 返回 0 且输出 scan JSON，不再报 unknown command
  - task-source-scan 既有行为不变
- promotion_gate: B1 判定继续，无覆盖者
- open_questions: []
- design_verdict: 实现不完整（usage 已声明但 dispatch 缺失）
- anchor_refs:
  - docs/system/workspace/scripts/runtime/freely:1098
  - docs/system/workspace/scripts/runtime/freely:26073
  - docs/system/workspace/scripts/runtime/freely:27104
- promoted_issue_id: I-20261210T111642Z-A
- promoted_issue_path: docs/B2-docs/runtime/command-dispatch/raw-20261210T111642Z/issues/I-20261210T111642Z-A.md
- milestone: M-20261210T111642Z-A
- session_refs: []
