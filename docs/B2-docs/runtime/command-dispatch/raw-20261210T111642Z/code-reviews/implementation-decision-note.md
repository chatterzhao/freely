# Implementation Decision Note — I-20261210T111642Z-A

- 决策：复用 `cmd_task_source_scan` 实现 `task-scan` 分派，不新增第二套扫描逻辑。
- 理由：lifecycle-v3 扫描能力已存在；缺陷仅在命令名到实现的映射断链。
- 拒绝方案：删除 usage 中的 `task-scan`（破坏 agent 引导）、另写 scan（重复实现）。
- 风险：极低；不改变 scan 输出与平台适配。
