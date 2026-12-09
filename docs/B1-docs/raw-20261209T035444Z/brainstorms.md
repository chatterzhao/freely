# Brainstorms — raw-20261209T035444Z

> 结论：**继续**，单一 candidate `C-20261209T035444Z-A`

## 0. 设计意图审计
- 关键词广搜：`IFLOW_apiKey`/`iflow -c -r`/`codex fork`/`resume --last` 命中 availability-manager SKILL.md 与 references；`AGENT_AI_TOOL`/`AI_FALLBACK_TOOLS`/slot-first 命中 tools.md「Runtime Availability Note」与 runtime；ACP family/alias 命中 tool-registry.toml。
- 三类分层：权威 = tools.md + tool-registry.toml + runtime；过时话术 = availability-manager SKILL.md 与 3 份 references；历史背景 = 旧 CLI 切号模型 brainstorms。
- 矛盾清单：SKILL.md 仍按「每工具原生 CLI 环境变量切号」书写，真源已迁到 ACP family/slot/alias + agent-table `AGENT_AI_TOOL` + slot-first recovery + cross-tool fallback。
- 二元决策：**继续**。证据：gitee IL1JGY（https://gitee.com/zhaoquan/freely/issues/IL1JGY）与 github #5179（https://github.com/chatterzhao/freely/issues/5179）同一 claim；原文比对**证伪**「当前 skill 与真源一致」。
- Q1 治理元数据修复；Q2 与 tools.md 共享职责，availability 真相归 agent-table/runtime；Q3 无反设计；Q4 现有门禁测字段/链接，补文档契约测试钉住语义。
- 治理动作：继续，回写 skill 正文与相关 references，与 tools.md/tool-registry.toml 一致。

## 1. 决策
方案 A（采用）：把 SKILL.md 核心流程/会话恢复/输入改成 ACP family+slot+alias 模型，不再手工注入每工具环境变量。
方案 B（否决）：保留旧话术仅补一段 ACP 说明——继续冲突。
方案 C（否决）：改 runtime 适配旧话术——实现细节侵入文档且背离真源。
