---
b1_id: B1-20261209T080840Z
phase_state: completed
source_raw: raw-20261209T080840Z
source_url: https://gitee.com/zhaoquan/freely/issues/IL1N4A
produced_candidate: C-20261209T080840Z-A
created_at: 2026-12-09
---
# B1_IBM: freely init 发现 overlay 工具

## 0. 设计意图审计（先于方案）
### B0 前置：关键词广搜 + 多文档交叉
关键词族表：
- 命令名：`freely init` / `_init_acp_tool_setup` → `docs/system/workspace/scripts/runtime/freely:21462`
- 机制名：`_list_tools` / `--list` → `tool-registry-query.py:122`（`--list` 才列举，且经 `_resolve_registry` 合并 overlay）
- 字段名：`overlay` / `acp-tool-config.toml` → `tool-registry-query.py:70-92`（4 层 overlay precedence）
- raw key：raw-20261209T080840Z → 双平台副本 OPEN

三类分层表：
- 当前生效实现：`freely:21479` 错误调用 `_list_tools`（query 脚本无此子命令）+ grep 兜底（只读系统 registry）｜权重：现状（缺陷）
- 历史局部文档：PRD 第 33 行把 init 渲染归 PR2（已知推迟）｜权重：背景
- 权威恢复点：raw issue 期望（改用 --list + 走 overlay）｜权重：当前真相

矛盾清单：`freely` 传 `_list_tools` 但 `tool-registry-query.py` 只认 `--list`；兜底 grep 不读 overlay → 自定义 ACP 工具永不发现。
平台 open issue 广搜：gitee IL1N4A / github #5192 同一 raw 双副本，无重复 owner。治理动作：继续。

### 外部锚点（引用原文）
- 门禁源码注释：`tool-registry-query.py:7`「python3 tool-registry-query.py <registry-path> --list (list all tool names)」
- 既有实现：`_resolve_registry`「4 层 overlay precedence」——`--list` 自动合并 overlay
- 既有测试：raw issue「实测 qoder ACP fork 正常但校验器查不到」类问题先例
- 配置约束：overlay 路径 `~/.freely/acp-tool-config.toml` + `<root>/.freely/acp-tool-config.toml`

判定（五选一）：**bug**——调用方式错误（不存在 `_list_tools` 子命令）+ 兜底只读系统 registry，绕过 overlay。
与既有断言冲突：无（不改 query 脚本语义，只改调用方）。
影响面：`freely:21479` 一行调用；不改 registry/overlay 机制。

## 0.1 全局适配反思（四问）
- Q1 类别：治理元数据修复 + 流程能力（init 工具发现）
- Q2 职责边界：与 `tool-registry-query.py --list` 共享发现职责；query 是单一真源，freely 只调用
- Q3 结构性冲突：若每个调用方自己解析 registry 会反设计 → 统一走 query --list
- Q4 门禁失配：无门禁改动；cross-platform gate 覆盖 shell 调用

## Input
- raw-20261209T080840Z，gitee IL1N4A / github #5192，fix，phase=proposed

## Problem
- init 用不存在的 `_list_tools` 子命令调用 query，失败后 grep 系统 registry，overlay 自定义工具不被发现，`FREELY_ACP_<TOOL>_BIN` 不自动填。

## Brainstorm
### Option A: 改用 query --list（含 overlay）
`python3 "$registry_query" "$registry" --list`，query 经 `_resolve_registry` 合并 4 层 overlay，自动发现自定义工具。
### Option B: 扩展 grep 兜底扫 overlay
手工解析 overlay TOML，重复 query 逻辑，反设计。
### Option C: 不改，等 PR2
不满足"独立于 PR2 的 bug"验收。

## Decision: Option A

## Candidate
- candidate_id: C-20261209T080840Z-A
- status: promoted
- milestone: M-20261209T080840Z-A
