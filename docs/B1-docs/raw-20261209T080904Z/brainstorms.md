# Brainstorms — raw-20261209T080904Z

> raw: `raw-20261209T080904Z`（Gitee IL1N4G / GitHub #5194）
> 结论：**继续**，单一 candidate `C-20261209T080904Z-A`

## 0. 设计意图审计（先于方案）

### 0.0 关键词广搜 + 多文档交叉

| 关键词族 | 范围 | 主要命中 |
|---|---|---|
| KW1 `FORK_MODE` / `fork_mode` | `scripts/runtime/` | `harness_status.py:24` 硬编码 dict；`harness_config.py:66` 另一份硬编码 dict |
| KW2 `supports_fork` | `tools/tool-registry.toml` | 4 个工具 `[*.session]` 均声明 `supports_fork = true` |
| KW3 `launch_kinds` | `tools/tool-registry.toml` | 4 个工具 acp 均含 `fork` |
| KW4 `capabilities.fork` | `scripts/runtime/`、`scripts/tests/` | `harness_config._capabilities` 与 `harness_status` 各自计算 |

三类分层：当前生效实现为两处硬编码 dict；权威恢复点为 registry 声明与 qoder 实测（ACP initialize 返回 fork=true）；无历史废弃文档。

矛盾清单：registry 声明 fork 能力，但校验器绕过声明；两处 dict 重复且无单一真源。

### 0.0.3 二元决策

**继续**：契约违约真实存在（自定义工具无法自证 fork），无其它 issue 覆盖。

### 0.0.4 平台 open issue 广搜

| platform | id | 可证伪断言 | 验证 |
|---|---|---|---|
| gitee | IL1N4G | 两处硬编码 dict 绕过 registry 声明 | 支持（源码直读） |
| github | #5194 | 同上镜像 | 支持 |

治理动作：继续，单点重构到 registry 驱动。

## 0.1 全局适配反思

Q1 治理元数据修复；Q2 与 registry 声明共享职责，最终判定归 registry；Q3 无反设计；Q4 现有门禁测存在性，补单测钉住语义。

## 1. 决策

方案 A（采用）：新增共享 helper，从 `session.supports_fork` + `session.fork_mode`（显式降级标注）+ `adapters.launch_kinds.acp` 计算 fork，写入 registry 的 4 个工具。方案 B（否决）：保留 dict 但同步更新——继续漂移风险。方案 C（否决）：只在 harness_status 修——两处结论仍不一致。

## 2. scope

`harness_config.py`、`harness_status.py`、`tool-registry.toml`、单测。
