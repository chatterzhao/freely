---
issue_id: I-20261210T111642Z-A
issue_path: docs/B2-docs/runtime/command-dispatch/raw-20261210T111642Z/issues/I-20261210T111642Z-A.md
phase_state: in_dev
---

- issue_id: I-20261210T111642Z-A

## Implementation Decision Note

- decision: 在 runtime/freely dispatch 表增加 `task-scan)` case，委托既有 `cmd_task_source_scan`。
- why_this: lifecycle-v3 扫描能力已存在，缺陷只在命令名到实现的映射断链；一处补丁即可恢复 usage 承诺的命令。
- alternatives_considered: 从 usage 删除 task-scan（破坏 agent/skill/raw 文档引导，否决）；另写独立 scan 实现（重复实现，违反单一真源，否决）。
- boundary_non_goals: 不改 scan 输出结构；不改 task-source-scan 行为；不改平台适配逻辑；不放宽门禁。
- residual_risk: task-scan 与 task-source-scan 为同义入口，后续若 lifecycle scan 与 source scan 语义分叉需重新评估；当前由回归测试钉住。
