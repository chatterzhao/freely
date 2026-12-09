# Brainstorms — raw-20261209T080757Z

> 结论：**继续**，单一 candidate `C-20261209T080757Z-A`

## 0. 设计意图审计
- 关键词广搜：`[a-z]+-(apikey|account)` / `%%-*` / `re.split` 命中 freely 多处与 harness_config.py:35；`aliases` / tool-registry.toml 命中 registry 真源。
- 三类分层：权威 = registry 已注册工具名与 aliases；局部实现 = 多处硬编码正则/取首段；目标 = 单一解析函数。
- 矛盾清单：`%%-*` 取首段与 `re.split` 对含连字符名字结果不一致；自定义工具名含连字符/数字/下划线时被拒。
- 二元决策：**继续**。证据：gitee IL1N43（https://gitee.com/zhaoquan/freely/issues/IL1N43）含实测矩阵；github 镜像同 claim；「现有约定可接受」被**证伪**（违反「新增 ACP 不改源码」）。
- Q1 开发治理修复；Q2 与 registry 解析共享职责；Q3 无反设计；Q4 门禁测命名存在性，补单测钉住解析语义。
- 治理动作：继续，共享 resolver 以最长已注册前缀匹配替换硬编码。

## 1. 决策
方案 A（采用）：抽 `resolve_base_tool(slot, registry)` 单一实现，runtime shell / query CLI / harness_config 共用。
方案 B（否决）：放宽正则为 `[a-z0-9_-]+`——仍与 registry 脱节，多处解析仍分歧。
方案 C（否决）：只改校验器——其它解析点继续错误。
