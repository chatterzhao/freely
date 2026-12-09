# Brainstorms — raw-20261209T032431Z

> 结论：**继续**，单一 candidate `C-20261209T032431Z-A`

## 0. 设计意图审计
- 关键词广搜：`tool:model:mode`（CONSTITUTION §7/§9、LAWS §7、PROJECT_INTENT、runtime）；`AGENT_AI_TOOL`/`AI_MODE`/`task_mode`（tools.md、runtime）；ACP family/alias（tool-registry.toml）。
- 三类分层：权威现状 = tools.md + tool-registry.toml + runtime；硬约束 = CONSTITUTION §7（旧话术）；历史背景 = 旧 brainstorms 中的 tool:model:mode 讨论。
- 矛盾清单：宪法仍列 codex/kiro-cli/iflow 为支持工具，而真源已迁到 4 个 ACP family + alias；`mode` 已拆成 `AI_MODE` 与 `task_mode` 两轴。
- 二元决策：继续。宪法只写 What/Why，工具细节归 LAWS/tools.md。
- Q1 生命周期/治理元数据修复；Q2 与 tools.md 共享职责，宪法不维护工具清单；Q3 无反设计；Q4 门禁测字段存在，补文档契约测试钉住语义。
- 平台广搜：gitee IL1J23（https://gitee.com/zhaoquan/freely/issues/IL1J23）与 github #5177（https://github.com/chatterzhao/freely/issues/5177）为同一 claim 的双副本，无其它 open issue 覆盖；可证伪断言「宪法工具清单已与 capability 真源同步」经原文比对**证伪**（§7 仍列 codex/kiro-cli/iflow）。

## 1. 决策
方案 A（采用）：改写 CONSTITUTION §7 为 ACP-adapter 模型，只写行为边界；§9 与 LAWS §7 同步术语。
方案 B（否决）：把 4 个 family/alias 全写进宪法——实现细节侵入硬约束。
方案 C（否决）：只改 tools.md——宪法与真源继续冲突。
