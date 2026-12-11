---
b1_id: B1-20261210T112020Z
phase_state: completed
source_raw: raw-20261210T112020Z
source_url: https://github.com/chatterzhao/freely/issues/5301
produced_candidate: C-20261210T112020Z-A
created_at: 2026-12-10
---

# Brainstorms — raw-20261210T112020Z

> 结论：**继续**，单一 candidate `C-20261210T112020Z-A`（新能力注册：hwdevspace ACP adapter）。

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉

- 关键词族表（搜 `docs/`、`bin/`、`.freely/`）：
  - `hwdevspace` → `.freely/agent-table.toml`（slot 当前为 codex-account-default）、`/root/.ai-auth/hwdevspace-account-default/settings.json`（本机真实 slot）、`http://localhost:8725/v1/config`（默认 provider=hwdevspace）。
  - `unknown adapter` / `_tool()` → `docs/system/workspace/scripts/runtime/harness_config.py:30`（按 `<tool>-account-` 切分 slot 得到 tool）。
  - `tool-registry` / `acp.binary` → `docs/system/workspace/tools/tool-registry.toml`（仅 claude/codex/opencode/cline 四个已注册 tool）。
  - `harness-status` / `REQUIREMENTS` → `docs/system/workspace/scripts/runtime/harness_config.py:13`（manager=resume/tools/skills，worker=session_new/tools/skills，reviewer=resume/tools/skills）。
- 怀疑多份文档：是。区分——当前实现（tool-registry.toml 四 tool）、权威契约（harness_config.py 的角色能力要求与 `_tool`/`_capabilities`/`_health`）、本机环境事实（hwdevspace slot + 本地模型网关 provider）。
- 三类分层表：
  - 当前生效实现：`docs/system/workspace/tools/tool-registry.toml`（权重：现状，仅四个 tool）。
  - 权威契约：`docs/system/workspace/scripts/runtime/harness_config.py`（权重：角色能力判定的真相源）。
  - 当前环境事实：`/root/.ai-auth/hwdevspace-account-default/settings.json` + `/v1/config` 默认 provider hwdevspace（权重：本机真实可用 ACP 账号与模型网关）。
- 矛盾清单：本机存在 `hwdevspace-account-default` 账号 slot 与 hwdevspace provider，但 registry 无 hwdevspace 条目；`harness_config._tool()` 把 slot 解析为 tool 后查不到 registry entry → `capabilities={}`、`health.ok=false`，三个角色 satisfied=false。registry 与真实环境脱节，非门禁设计错误。
- 二元决策：**继续**。证据：gitee IL1YI3（https://gitee.com/zhaoquan/freely/issues/IL1YI3）、github #5301（https://github.com/chatterzhao/freely/issues/5301）为同一 claim；`freely harness-status --json` 实测三角色 `unknown adapter 'hwdevspace'`。

### 外部锚点（引用原文，至少两类）

- 权威契约：`docs/system/workspace/scripts/runtime/harness_config.py`「`REQUIREMENTS = {"manager": ["resume", "tools", "skills"], "worker": ["session_new", "tools", "skills"], "reviewer": ["resume", "tools", "skills"]}`」与「`head = re.split(r"-(?:apikey|account)-", slot, maxsplit=1)[0]`」。
- 当前实现：`docs/system/workspace/tools/tool-registry.toml`「`[opencode.acp] binary = "opencode"; args = ["acp"]`」「`acp = "fresh,resume,fork,fresh_with_handoff,prompt"`」。
- 既有验收表现状：`freely harness-status --project /root/workspace/freely --json` 实测「`"tool": "hwdevspace", "known": false, "satisfied": false, "warnings": ["unknown adapter 'hwdevspace' ..."]`」。
- 本机环境事实：`/root/.ai-auth/hwdevspace-account-default/settings.json`「`{"permissionMode": "bypassPermissions", "env": {}}`」；`/v1/config`「`"default_provider":"hwdevspace"`」。

### 判定（五选一，必须给证据）

- **实现未完成**（环境已有 hwdevspace ACP 账号与模型 provider，但 freely 的 registry 未注册该 tool/adapter，导致角色能力判定全部失败）。这是 capability registration gap，不是设计错误、不是 bug 复现、不是实现偏差。

### 与既有断言的冲突

- 无。补一个 registry 条目不与任何既有断言冲突；harness 现有的 `_tool`/`_capabilities`/`_health` 判定逻辑保持不动。

### 影响面

- `docs/system/workspace/tools/tool-registry.toml`（新增 hwdevspace tool 定义）。
- `docs/system/workspace/scripts/runtime/harness_config.py` 或 registry 查询所依赖的能力映射（若走别名方案则无需改代码）。
- 新增 harness/registry 单测：断言 hwdevspace 三角色 satisfied=true、known=true、binary 可用。
- 本机 `.freely/agent-table.toml` 三个角色 slot 切到 `hwdevspace-account-default`（本地配置，验证用）。

## 0.1 全局适配反思（四问）

- Q1 类别：流程能力（新增可被 runtime/agent/CLI 长期消费的 ACP adapter 注册）。
- Q2 职责边界：与既有 `tool-registry.toml` tool 注册共享职责；最终判定归 `harness_config.py` 的 `_tool`/`_capabilities`/`_health`，本变更只补数据，不改判定逻辑。
- Q3 结构性冲突：按字面实现不产生反设计；不要求「每个 slot 一个工位」或「每次注册都走 IBM」。
- Q4 门禁失配：现有 harness gate 测的是 tool 是否 known + 能力满足；本轮变更维度也是同一维度，一致，无需改判据模型。

## Input

- raw issue `raw-20261210T112020Z`，平台 gitee IL1YI3 / github #5301，severity P2。
- 本机事实：ACP 账号 slot `hwdevspace-account-default` 存在；本地模型网关默认 provider 为 hwdevspace（base_url http://127.0.0.1:8725/v1）。
- 可用 ACP 二进制：`opencode`（`/usr/local/nodejs/bin/opencode`，已注册 acp args=["acp"]）、`cline`（`--acp`）。

## Problem

把 `.freely/agent-table.toml` 三个角色 slot 改为 `hwdevspace-account-default` 后，`freely harness-status --json` 报三个角色 `known=false`、`satisfied=false`、`warnings: unknown adapter 'hwdevspace'`。root cause：registry 没有 hwdevspace 条目，`_tool()` 解析出 tool=hwdevspace 后 `_capabilities` 返回空、`_health` 返回 binary missing/not_applicable。影响：本机无法用现成的 hwdevspace ACP 自举 freely。

## Brainstorm

### Option A（采用）：在 tool-registry.toml 注册 hwdevspace tool，ACP 二进制复用本机 opencode

- 新增 `[hwdevspace]` 条目：`binary_resolution="path"`、aliases=[]；`[hwdevspace.acp] binary="opencode" args=["acp"]`、install_method=npm、download_url 指向 opencode；`[hwdevspace.slot]` 复用 opencode 的 `OPENCODE_CONFIG` settings.json 机制；`[hwdevspace.adapters.launch_kinds.acp]` 声明 `fresh,resume,fork,fresh_with_handoff,prompt`，使 manager/reviewer 的 resume 与 worker 的 session_new 均满足。
- 优点：保留「hwdevspace 是一个独立 adapter」的语义，harness 不需改代码；slot 名 `hwdevspace-account-default` 天然解析为 tool=hwdevspace。
- 缺点：slot 配置文件 `settings.json` 当前是 Claude 格式（permissionMode），需要兼容 opencode 的 `permission` 字段或让 opencode 容错。

### Option B（否决）：把 hwdevspace 作为 opencode 的 alias

- 优点：改动最小（一行 aliases）。
- 缺点：语义错误——harness 会把 tool 报成 opencode，且无法表达「hwdevspace 账号绑定本地 provider」的独立身份；本机 slot 名前缀 hwdevspace 与 alias 链路含义不符。

### Option C（否决）：改 harness_config.py 硬编码 hwdevspace

- 优点：直接。
- 缺点：把 tool 能力硬编码进运行时，违背 registry-as-single-truth 架构；引入项目特定例外，违反吃自己的狗粮规则。

## Decision: Option A

理由：registry 是 adapter/tool 的唯一真源；新增一个 tool 条目即可让 `_tool`/`_capabilities`/`_health` 全部自然满足，且不改运行时代码、不引入硬编码例外。ACP 二进制复用本机已安装且已验证的 opencode，降低安装风险；provider 通过 slot settings.json 的 env 指向本地 hwdevspace 网关。

## Candidate

- candidate_id: C-20261210T112020Z-A
- status: promoted
- milestone: M-20261210T112020Z-A
