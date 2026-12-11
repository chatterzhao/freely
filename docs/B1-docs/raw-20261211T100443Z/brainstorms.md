---
b1_id: B1-20261211T100443Z
phase_state: completed
source_raw: raw-20261211T100443Z
source_url: https://gitee.com/zhaoquan/freely/issues/IL27HJ
produced_candidate: C-20261211T100443Z-A
created_at: 2026-12-11
---

# B1_IBM: acp-bridge start 握手挂起

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉
- 关键词族表（≥3 组；搜 docs/ bin/ .freely/）:
  - 机制名 `ACP binary / initialize / server_ready / handshake` → `docs/system/workspace/scripts/runtime/acp-bridge.py`（start_server L225-257、_send_request L474-535）。
  - 字段名 `satisfied / capabilities_for / launch_kinds` → `docs/system/workspace/scripts/runtime/harness_status.py`、`docs/system/workspace/tools/tool-registry.toml`（opencode L262-340、hwdevspace L468-510）。
  - 命令名 `ACP bridge 不可用 / _acp_available / owner lane` → `docs/system/workspace/scripts/worktree/pr-review-guarded`（L411-415、L810）。
  - raw key `20261211T100443Z / 20261211T085435Z / 20261210T140952Z` → `docs/milestones.md`、`docs/B1-docs/raw-20261210T140952Z/issue.md`。
- 怀疑多份文档: 是。ACP 相关实现散落在「当前 acp-bridge.py」「harness_status 能力声明」「tool-registry 声明式能力」三处；声明层（registry 说 opencode 支持 acp=fresh,resume）与现实层（opencode acp 握手无响应）冲突。历史 `acp-bridge-fallback` / `acp-bridge-fallback-observability` 是局部修复，不是握手协议真相。
- 三类分层表:
  - 当前生效实现: `acp-bridge.py` + `harness_status.py`（权重：现状，以代码为准）。
  - 历史局部文档: `docs/B2-docs/runtime/acp-bridge-fallback/*`、`.../acp-bridge-fallback-observability/*`（权重：仅背景，说明 fallback 语义，不代表握手可用）。
  - 当前权威恢复点: 本 raw 的现象/期望（P1，dogfood 实测挂起两次）+ tool-registry 的 opencode/hwdevspace acp 声明（权重：当前真相——声明了但实际未验证）。
- 矛盾清单: tool-registry 声明 opencode/hwdevspace 的 `launch_kinds.acp = fresh,resume,fork`，harness_status 据此报 `satisfied=true`；但 dogfood 实测 `opencode acp` / `hwcloud serve --acp` 在 initialize 阶段无响应、socket 永不就绪。即「声明能力」与「可握手能力」冲突，声明侧必须降级。
- 平台 open issue 广搜: 按关键词在 GitHub/Gitee 检索，命中相关 open issue：`raw-20261211T085435Z`（dogfood ACP 工位链路未走通）、`raw-20261211T102209Z`（DB RPC socket 缺失静默降级）、`raw-20261210T113304Z`（harness-status 忽略项目级 acp-tool-config）。均为可证伪断言，未决（尚未在本工位实测），治理动作=依赖排序：本 issue 先修握手 fail-closed 与声明诚实化，其余作为后续。
- 二元决策: **继续**。理由：dogfood 实测可复现的 P1 缺陷，导致 agent 无法自主委派；无覆盖者（相关 issue 只覆盖 fallback/观测/工位链路，不覆盖握手超时+fail-closed+声明降级）。

### 外部锚点（引用原文，至少两类）:
  - 设计文档: `docs/system/workspace/tools/tool-registry.toml:272`「binary = "opencode"; args = ["acp"]」+ 同文件 L323 `[opencode.adapters.launch_kinds] acp = "fresh,resume,fork,fresh_with_handoff,prompt"`。
  - 既有验收测试: `docs/system/workspace/scripts/tests/unit/test-acp-bridge-v2-missing-fallback.py`「assert not bare_exit … assert 'legacy' … rc == 0」——确立 fallback 必须可诊断的先例。
  - 门禁源码/日志语义: `acp-bridge.py:16` `_record_acp_impl(... unavailable=True, fallback_to="legacy")`；`harness_status.py:224` `satisfies(value) -> value is True or value == "native"`。
  - 既有同类实现: `pr-review-guarded:413-414`「_acp_available=0; _acp_unavailable_reason="owner lane: no delegated worker session"」——已有失败→owner lane 的语义，但缺可观测交接记录。
- 判定（五选一，附证据）: **实现未完成**（声明层声称支持、实现层握手不可达且失败路径不清场）。证据：dogfood 两次挂起 + `start_server()` 失败异常路径无进程清理 + harness_status 仅凭声明报 satisfied。
- 与既有断言的冲突: 有。registry「支持 acp」与实测「握手无响应」冲突；谁该改——registry/harness_status 的声明侧必须降级为 unsupported，而非放宽实现判定。
- 影响面: `acp-bridge.py`（握手超时、失败清场、交接记录）、`harness_status.py` + `tool-registry.toml`（声明诚实化）、`pr-review-guarded`/owner lane（交接可观测）。

## 0.1 全局适配反思（四问）
- Q1 类别: 流程能力（ACP 桥可用性）+ 治理元数据修复（能力声明诚实化）。
- Q2 职责边界: 与既有 `acp-impl fallback`（`_record_acp_impl`）共享「ACP 不可用时回退」职责；最终判定归 `acp-bridge` 运行时（握手是否成功），声明层只跟随、不越权判定。
- Q3 结构性冲突: 无反设计。不是「每个工具一个握手实现」，而是统一握手协议 + 声明层如实标注支持与否。
- Q4 门禁失配: 现有 harness-status 门禁测「字段/存在性」（launch_kinds 是否声明），本轮维度是「握手是否可达」。不一致 → 先改判据模型（增加 `acp.handshake_supported` 声明字段并让 satisfied 依赖它），不绕过门禁。

## Input
- raw-20261211T100443Z（Gitee IL27HJ / GitHub 镜像），fix，P1；dogfood-freely 实测：harness-status 三角色 satisfied=true，但 `opencode acp`、`hwcloud serve --acp` 握手挂起 >3 分钟、socket 永不就绪，pr-review-guarded 退回人工审查。

## Problem
- 三个独立子问题共根因「ACP 不可用性未被诚实处理」：
  1. `start_server()` 的 initialize 握手失败时无硬超时语义保障、不清场子进程、不留诊断码 → 孤儿进程 + 挂起。
  2. harness_status 仅凭 tool-registry 声明报 satisfied=true，未验证握手是否能完成 → 假阳性。
  3. 失败→owner lane 切换无结构化交接记录（谁接手、为何切换）→ 不可观测。

## Brainstorm
### Option A: 为 opencode/hwcloud 实现真实 initialize 握手适配
- 需要逆向 `opencode acp` / `hwcloud serve --acp` 的 JSON-RPC 帧格式与初始化序列，协议可能在版本间漂移，token 与实测成本高。与用户「小任务测试走通、不浪费 token」的约束相悖。

### Option B: 握手硬超时 + fail-closed 清场 + 声明层降级 + 交接记录
- 运行时：握手超时（默认 15s，env 可配）fail-closed，清理子进程/后代/pid/socket，输出结构化诊断码 `ACP_HANDSHAKE_FAILED`，并写 `owner_lane` 交接记录。
- 声明层：registry 增加 `acp.handshake_supported`，opencode/hwdevspace 标 false，harness_status 据此把 session_new/resume/fork 标 `unsupported`，satisfied=false。
- 成本低、可单测复现、与「自动切换回 owner lane」既有语义一致。

## Decision: Option B
- 理由：Option A 协议漂移风险高且违背 token 约束；Option B 让「不可用」被快速、可观测、无残留地表达，并把假 satisfied 纠正为真实 unsupported，正好满足 raw 的三条期望。这是 bug（声明与实现不一致 + 失败路径不清场），按五选一归为「实现未完成」。

## Candidate
- candidate_id: C-20261211T100443Z-A
- status: promoted
- milestone: M-20261211T100443Z-A
