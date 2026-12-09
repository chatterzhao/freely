---
b1_id: B1-20261209T080723Z
phase_state: completed
source_raw: raw-20261209T080723Z
source_url: https://gitee.com/zhaoquan/freely/issues/IL1N3V
produced_candidate: C-20261209T080723Z-A
created_at: 2026-12-09
---

# B1_IBM: registry 死配置 permission.mechanism / bridge_socket_suffix 运行时零读取

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉

关键词族表（搜 docs/ bin/ .freely/）：

| 组 | 关键词 | 主要命中 |
|---|---|---|
| 功能名 | permission.mechanism | `tool-registry-query.py:17`（docstring 举例）、`tool-registry.toml`（4 处声明）、本 raw issue |
| 机制名 | session/set_mode | `runtime/acp-bridge.py:584-627`、`runtime/run-acp-prompt.py`、`docs/B2-docs/acp/**` |
| 字段名 | bridge_socket_suffix | `tool-registry.toml:65,174,278,380`、`tool-registry.toml.example`、`raw-20260624T013737Z` |
| 命令名 | _tool_registry_get / acp-tool-config | `runtime/freely:107`、`tool-registry-query.py`、`scripts/tests/test-acp-tool-config.py`、`B2-docs/tooling/acp-tool-config/raw-20261205T071215Z` |
| raw key | 20261209T080723Z | 本 issue、Gitee IL1N3V / GitHub 5190 |

怀疑多份文档：是——registry 存在 system `tool-registry.toml`、示例 `tool-registry.toml.example`、用户 overlay `~/.freely/acp-tool-config.toml` 与 `<root>/.freely/acp-tool-config.toml` 四层；不能只读一份下结论。

三类分层表：

| 层 | 路径 | 权重 |
|---|---|---|
| 当前生效实现 | `docs/system/workspace/scripts/runtime/acp-bridge.py`、`tool-registry-query.py`、`runtime/freely` | 现状（真相） |
| 历史局部文档 | `raw-20260624T013737Z`、`raw-20260630T124528Z/brainstorms.md`（讨论 bridge_socket_suffix） | 仅背景 |
| 当前权威恢复点 | `B2-docs/tooling/acp-tool-config/raw-20261205T071215Z`（overlay 合并语义）、本 raw issue 证据段 | 当前真相 |

矛盾清单：`tool-registry.toml` 注释把 `permission.mechanism` 描述为契约（"apply via ACP session/set_mode RPC"），但运行时唯一判定是 `acp-bridge.py` 的 binary 名硬编码 `_is_claude_acp`；二者冲突，`bridge_socket_suffix` 同样只有声明无读取。overlay 合并语义已由 raw-20261205T071215Z 落地，本轮不得改动 `_merge_registries`。

平台 open issue 广搜：`platform-adapter.py search-all permission.mechanism bridge_socket_suffix` 因搜索结果字符串化触发 `AttributeError`（读取降级，记为 unknown，不视为无命中）。本地交叉检索显示本 raw 是唯一以「registry 死配置」为诉求的 open 项；`raw-20261209T080930Z` 仅把本问题作为「不引入新配置面」的反例引用，属依赖排序而非重复。

二元决策：继续（接线 `permission.mechanism`，移除 `bridge_socket_suffix`），不 dropped——诉求未被任何 owner issue 覆盖，且 qoder 实测需要该能力。

### 外部锚点（引用原文，至少两类）

- 设计文档：`docs/system/workspace/tools/tool-registry.toml:67`「mechanism = "session_set_mode"      # apply via ACP session/set_mode RPC」。
- 既有实现：`runtime/acp-bridge.py:585`「session/set_mode is claude-agent-acp specific. opencode/codex don't support it.」。
- 既有验证断言：`B2-docs/tooling/acp-tool-config/raw-20261205T071215Z/issues/I-20261205T071215Z-A.md`「tool-registry-query.py 合并项目 acp-tool-config.toml（整块覆盖、custom 为准）」。
- 实测证据：本 raw issue「qoder 的 ACP session/new 返回 5 种 mode ... 支持 session/set_mode，但因 binary 名不含 claude-agent-acp，该机制被静默跳过」。

- 判定（五选一）：**实现不完整**——配置面意图已声明且 overlay 可读取，但运行时消费端缺失，是典型"接线未完成"。
- 与既有断言的冲突：有——"新增 ACP 不改源码"目标与 binary 名硬编码冲突；必须改消费端判据，不改配置语义。
- 影响面：`runtime/freely` bridge 启动参数传递、`runtime/acp-bridge.py` 模式判定、`tool-registry.toml` + `.example` 字段集；不改 overlay 合并语义、不改门禁。

## 0.1 全局适配反思（四问）

- Q1 类别：流程能力（运行时配置接线），附带治理元数据清理（死字段移除）。
- Q2 职责边界：与 `acp-tool-config` overlay 合并机制共享配置读取职责；最终判定归 `acp-bridge` 的 permission mechanism 分派，registry 只提供声明。
- Q3 结构性冲突：按字面"为每种工具加分支"会产生反设计；改判据为声明式 `mechanism == session_set_mode`，自定义工具零源码改动。
- Q4 门禁失配：现有门禁测字段存在性/路径，本轮改运行时读取，维度不一致 → pre-tests 必须落到"bridge 实际发起 RPC"与"字段零残留"两类断言，不靠放宽门禁。

## Input

`docs/B1-docs/raw-20261209T080723Z/issue.md`（Gitee IL1N3V / GitHub #5190，P1）；原工位 `fix/raw-20261209T080723Z-permission-mechanism-wiring` 已存在，含未提交 issue.md。

## Problem

registry 声明的 `permission.mechanism` / `bridge_socket_suffix` 全仓库零运行时读取；`acp-bridge` 用 binary 名硬编码决定是否 `session/set_mode`，导致支持该 RPC 的自定义 ACP 工具（qoder）无法纯配置启用。

## Brainstorm

### Option A: 移除死字段
删除两个字段及注释，消除误导。代价：qoder 等工具仍无法启用 session/set_mode，与"新增 ACP 不改源码"目标冲突。

### Option B: 接线 permission.mechanism + 移除 bridge_socket_suffix
`freely` 启动 bridge 时读取 `permission.mechanism` 并传入；`acp-bridge` 以 mechanism 判定是否调用 `session/set_mode`，无机制时回退旧 binary 判定保证 4 工具不回归；删除 `bridge_socket_suffix`（与 base_tool socket 命名重复）。代价：改动两处运行时文件，需新增接线测试。

### Option C: 接线两个字段
同时让 `bridge_socket_suffix` 参与 socket 命名。代价：与 base_tool 命名语义重复，双源冲突风险，且无用户实际诉求。

## Decision: Option B

理由：qoder 实测确实需要 `session/set_mode`（issue 原文），移除方案会丢能力；`bridge_socket_suffix` 复用 base_tool 已覆盖，保留只会制造双源。Option B 兼顾"接线真需求"与"零死配置"，且不触碰 overlay 合并语义。

## Candidate

- candidate_id: C-20261209T080723Z-A
- status: promoted
- milestone: M-20261209T080723Z-A
- promoted_issue_id: I-20261209T080723Z-A
