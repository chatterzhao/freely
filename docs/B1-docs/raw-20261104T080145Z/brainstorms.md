---
b1_id: B1-20261104T080145Z
phase_state: completed
source_raw: raw-20261104T080145Z
source_url: https://gitee.com/zhaoquan/freely/issues/IKSWC0
produced_candidate: C-20261104T080145Z-A
created_at: 2026-11-04
---
# B1_IBM: ACP bridge 双实现 fallback 掩盖真实失败

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉
关键词族表（≥3 组，搜 docs/ bin/ .freely/）：
- 功能名/机制名：`acp-bridge` → `docs/system/workspace/scripts/runtime/acp-bridge.py`、`docs/B2-docs/acp/acp-bridge-path-sync`、`docs/B2-docs/acp/acp-bridge-crash-resilience`
- 环境变量/字段名：`acp_impl`、`FREELY_ACP_USE_SDK`、`FREELY_ACP_LEGACY_FALLBACK` → `docs/B1-docs/raw-20261104T080145Z/issue.md`（仅本 issue，实现中尚无 acp_impl）
- 命令名：`ensure-acp-binary` → `docs/system/workspace/scripts/runtime/ensure-acp-binary`、`docs/B1-docs/raw-20260704T004227Z/brainstorms.md`、`raw-20260630T124528Z/candidates.md`
- 概念名：`fallback` / `SDK` / `legacy` → `docs/epics-map.svg`、`docs/B1-docs/raw-20260720T111149Z/issue.md`、`raw-20260704T004227Z/issue.md`

怀疑多份文档：是——ACP bridge 有当前实现（acp-bridge.py 双路径 + acp_bridge_v2.py SDK）、历史局部文档（多个 raw 的 brainstorms 讨论 SDK 迁移）、权威恢复点（issue.md 的修复方案）。不能只读一份下结论。

三类分层表：
- 当前生效实现：`docs/system/workspace/scripts/runtime/acp-bridge.py:11-20`（运行时按 env 选择 SDK/legacy，SDK 不可用静默 fallback）｜权重：现状
- 历史局部文档：`docs/B1-docs/raw-20260704T004227Z/brainstorms.md`（早期 SDK 可用性讨论）、`raw-20260630T124528Z`（ensure-acp-binary 下载机制）｜权重：仅背景
- 当前权威恢复点：`docs/B1-docs/raw-20261104T080145Z/issue.md` 的修复方案与验收标准｜权重：当前真相

矛盾清单：`acp-bridge.py:11` 的注释说"falling back to legacy"是 warn（stderr print），但 issue.md 证据段指出"回退失败后仍可能返回成功语义，调用方无法判断实际走了哪条路径"——warn 不是结构化记录，session 元数据里没有 acp_impl。两者冲突：实现认为 warn 足够，issue 要求可查询的实现标识与错误码。

平台 open issue 广搜表（`platform-adapter.py search-all "ACP bridge"`）：
- gitee：本 issue IKSWC0（OPEN）—— 命中，owner
- github：本 issue #4173（OPEN）—— 命中，同 raw 副本
- 其余命中为历史 raw 的 brainstorms（raw-20260704T004227Z / raw-20260630T124528Z / raw-20260624T004510Z），均为已完成/absorbed 的历史讨论，非当前 open 断言
- 注：本轮 `search-all` 因平台返回格式变化抛 `AttributeError: 'str' object has no attribute 'get'`（platform-adapter.py:2085），属 tooling bug，已记录 sync debt；本地广搜已覆盖关键词族

issue 即 claim：IKSWC0/#4173 断言"SDK 调用失败被 fallback 掩盖"——验证：`acp-bridge.py:13-20` 的 `except ImportError` 只捕获导入失败（不可用），不捕获运行时调用失败；但 issue 说的是"调用失败"——需在 §0 判定里区分"不可用"（应 fallback）与"调用失败"（应暴露）。**支持（部分）：导入失败确实静默 fallback；调用失败是否静默需看 v2 实现**。

多 issue 治理表（三态）：IKSWC0/#4173 为同一 raw 的双平台副本（完全重复，收敛到唯一 owner）；历史 raw 均 absorbed，无 open 断言；无部分覆盖/依赖排序问题。

治理动作追问：本 issue **继续**（实现 acp_impl 记录 + 区分不可用/失败 + 结构化告警 + 契约测试），无 absorbed/dropped。证据：IKSWC0 原文「SDK 路径的真实 bug 长期不被发现…排障时无法确定当前会话用的是哪套实现」。

### 外部锚点（引用原文，至少两类）
- 门禁/实现源码注释：`docs/system/workspace/scripts/runtime/acp-bridge.py:4-6`「Routes to acp_bridge_v2.py (SDK-based) by default. Set FREELY_ACP_USE_SDK=0 to use the legacy...」
- 既有验收测试/证据：issue.md 验收标准「GREEN：每个 ACP session 记录 `acp_impl`，日志可查」「GREEN：SDK 调用失败时不再静默回退，必须有错误码」
- 既有同类实现：`docs/system/workspace/scripts/runtime/ensure-acp-binary`（工具缺失即整段跳过、只留 warn——与 fallback 同模式的另一处症状）
- 设计约束：issue.md 边界（隐含）——修复不应删除 SDK 路径或强迫所有用户切 SDK

判定（五选一，附证据）：**实现不完整**——运行时选择逻辑已有（env 控制 + SDK import 检查），但缺少 (a) 实现标识 acp_impl 的持久化/可查询、(b) "不可用"与"调用失败"的区分、(c) 结构化告警与指标、(d) 双实现契约测试。证据：`acp-bridge.py:11-20` 只有 import 检查与 stderr print，无上述四项。

与既有断言的冲突：有——实现认为 stderr warn 足够，issue 要求 session 元数据可查 acp_impl + 错误码。谁该改：实现该改（补字段与错误暴露），不放宽验收。

影响面：`acp-bridge.py` 入口路由、`acp_bridge_v2.py` 错误传播、session 元数据、日志/指标、双实现契约测试。

## 0.1 全局适配反思（四问）
- Q1 类别：流程能力（可观测性与错误语义）——非生命周期/副本传播
- Q2 职责边界：与 ensure-acp-binary（工具可用性）、acp_bridge_v2（SDK 实现）共享职责；最终判定归 bridge 入口的路由与错误传播
- Q3 结构性冲突：按字面"每次 SDK 失败都 fallback"会产生"真实缺陷被系统性掩盖"的反设计 → 改判定：仅"不可用"允许 fallback，"调用失败"必须显式失败
- Q4 门禁失配：现有测试可能只测"bridge 能连上"，不测"走的哪条实现/失败是否暴露" → 先补契约测试判据，不放宽门禁

## Input
- raw-20261104T080145Z，gitee IKSWC0 / github #4173，P2，phase_state=proposed
- 核心诉求：ACP bridge 双实现 fallback 不掩盖真实失败，acp_impl 可查，调用失败有错误码

## Problem
- 现象：SDK 与 legacy 双路径，SDK 不可用时静默回退，调用失败也可能返回成功语义
- 根因：入口只做 import 可用性检查，无实现标识、无失败分类、无结构化告警

## Brainstorm
### Option A: 入口显式记录 acp_impl + 分类错误
在 acp-bridge.py 入口确定实现（sdk/legacy），写入 session 元数据与日志；仅 ImportError（不可用）允许 fallback，SDK 调用期异常必须向上抛并带错误码。补双实现契约测试。
### Option B: 移除 legacy 路径
彻底删掉 legacy，只用 SDK。缺点：破坏 FREELY_ACP_USE_SDK=0 的现有用户，违反边界。
### Option C: 只加日志告警
仅补结构化告警，不改错误语义。缺点：调用失败仍被掩盖，验收第二条不满足。

## Decision: Option A
采用入口记录 acp_impl + 错误分类 + 结构化告警 + 契约测试；不删 legacy（保兼容），不绕过门禁。

## Candidate
- candidate_id: C-20261104T080145Z-A
- status: promoted
- milestone: M-20261104T080145Z-A
