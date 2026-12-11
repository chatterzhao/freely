# Brainstorms — raw-20261210T111642Z

> 结论：**继续**，单一 candidate `C-20261210T111642Z-A`

## 0. 设计意图审计
- 关键词广搜：`task-scan` 命中 runtime/freely:1098（usage）与 :27104 附近（dispatch case 列表）；`cmd_task_source_scan` 命中 runtime/freely:26073；`scan-lifecycle` 命中 docs/system/workspace/scan-lifecycle-design.md；`unknown command` 命中 runtime/freely 的 dispatch default 分支。
- 三类分层：当前生效实现 = `cmd_task_source_scan`（lifecycle-v3 输出）；权威使用说明 = usage 文本 + scan-lifecycle-design.md；过期/无实现 = `task-scan` 命令名（仅有文档声明，无代码）。
- 矛盾清单：usage 与 runtime dispatch 不一致——usage 声明 `freely task-scan`，dispatch 仅注册 `task-source-scan`，且无 `cmd_task_scan` 定义。
- 二元决策：**继续**。证据：本机执行 `freely task-scan --json` 返回 `[ERROR] unknown command: task-scan`；gitee IL1YGV（https://gitee.com/zhaoquan/freely/issues/IL1YGV）、github #5299（https://github.com/chatterzhao/freely/issues/5299）为同一 claim，无既有覆盖者。
- Q1 流程能力（CLI 命令面）；Q2 与 `task-source-scan` 共享职责，复用其实现；Q3 无反设计；Q4 门禁测的是生命周期/路径，本轮补的是命令可达性，需以单测钉住。
- 治理动作：继续，补 `task-scan` 分派并加 RED 测试。

## 1. 决策
- 方案 A（采用）：在 runtime 分派表增加 `task-scan` case，委托 `cmd_task_source_scan`，保持 usage 与实现一致。
- 方案 B（否决）：从 usage 删除 `task-scan`——会破坏大量引用该命令的 agent 文档与 skill 引导。
- 方案 C（否决）：新增独立的 lifecycle scan 实现——超出本 issue 的 bug 修复边界，且与既有 scan 重复。
