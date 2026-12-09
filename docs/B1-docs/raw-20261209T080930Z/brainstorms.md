---
b1_id: B1-20261209T080930Z
phase_state: completed
source_raw: raw-20261209T080930Z
source_url: https://gitee.com/zhaoquan/freely/issues/IL1N4M
produced_candidate: C-20261209T080930Z-A
created_at: 2026-12-09
---

# B1_IBM: ACP usage 字段命名兼容（camelCase 工具上下文追踪失效）

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉
- 关键词族表（≥3 组；搜 docs/ bin/ .freely/）:
  - 字段名族 `usage` / `total_tokens` / `totalTokens` / `input_tokens` / `inputTokens` → `docs/system/workspace/scripts/runtime/acp-bridge.py`、`docs/system/workspace/scripts/runtime/run-acp-prompt.py`、`docs/system/workspace/scripts/runtime/freely`（jsonl token_count 读取，另一数据源）
  - 机制名族 `_track_context_ratio` / `context_ratio` / `CONTEXT_WARN_RATIO` / `ROTATE_ON_CONTEXT_COMPACTED` → `runtime/acp-bridge.py:441-468`、`runtime/freely:17054`、`runtime/interruption-manager-handler`、`docs/system/workspace/tools.md`
  - 配置/真源族 `model_context_window` / `contextWindow` / `availableModels` / `usage.field_map` / `tool-registry` → `runtime/acp-bridge.py:448-458`、`docs/system/workspace/tools/tool-registry.toml`
  - raw key `20261209T080930Z` → `docs/B1-docs/raw-20261209T080930Z/issue.md`
- 怀疑多份文档: 是——usage 语义存在三处「局部真相」：bridge 写 ratio、client 打 `[CACHE]`、`freely` 读另一份 jsonl token_count；三者对字段命名的假设各不相同，只读任一处都会漏判。
- 三类分层表:
  - 当前生效实现: `docs/system/workspace/scripts/runtime/acp-bridge.py`（`_track_context_ratio`，写 `.freely/run` 下 ratio 标记）、`docs/system/workspace/scripts/runtime/run-acp-prompt.py`（`[CACHE]` 证据行）、`docs/system/workspace/scripts/runtime/freely`（jsonl token_count → ratio 的第二条读取路径）（权重：现状）
  - 历史局部文档: `docs/B2-docs/ibm/session-lifecycle-rotation-and-handoff-governance/raw-20260316-1801`、`docs/B2-docs/ibm/token-efficient-session-continuity-and-rotation-governance/raw-20260319-0018`（权重：仅背景，不能当现状）
  - 当前权威恢复点: `docs/system/workspace/tools.md`（「high context-window usage」是轮转触发之一）、`.freely/config.toml` 的 `CONTEXT_WARN_RATIO` / `CONTEXT_ROTATE_RATIO`、`docs/LAWS.md` §2C（能力真源归 `docs/system/**`）（权重：当前真相）
- 矛盾清单:
  - 同文件内不一致：`acp-bridge.py` 读 usage 只用 snake_case（`total_tokens` / `model_context_window`），但同一函数读 models 时已用 camelCase（`contextWindow`）——同一处对命名风格的双重假设。
  - 读侧 vs 配置面：`tools.md` 承诺「context-window usage 触发轮转」，但 camelCase ACP 工具下 usage 全为 0 → ratio 永不写 → 承诺失效（配置面存在、生效面缺失）。
  - 写侧 vs 证据面：`run-acp-prompt.py` 只兼容 Anthropic/OpenAI+DeepSeek 三种 snake_case 风格，注释「Supports both Anthropic and DeepSeek cache field names」把兼容范围写死为两类，camelCase（qoder 类 ACP 实现，实测返回 `inputTokens/outputTokens/totalTokens/cachedReadTokens/cachedWriteTokens`）无路可走。
  - 顺带记录（非本 issue）：B0 要求的 `platform-adapter.py search-all` 当前因 `_gh_available` 未 import `shutil`（NameError→dict）与 `search_all_platform_open_issue` 未做 list 守卫而崩溃；本次 B0 改用双平台清单式核对，缺陷留待独立 raw 收敛。
- 二元决策: 继续（方向：把 usage 字段解析收敛为单一一处多命名风格兼容的规范化器，bridge 与 client 共用；不改 registry 配置面、不放宽门禁）

### 外部锚点（引用原文，至少两类）:
  - 设计文档: `docs/system/workspace/tools.md`「Current rotation triggers include `context compacted`, missing resume evidence, local `resume_streak` threshold, and high context-window usage.」与「When context-window usage first crosses the local warn threshold, the next prompt should first refresh the phase-appropriate continuity artifact before continuing.」
  - 现有源码注释: `runtime/run-acp-prompt.py:614`「# Supports both Anthropic and DeepSeek cache field names」——声明了多来源意图，但只覆盖 snake_case 两族
  - 既有同类实现: `runtime/acp-bridge.py:455-456`「`available[0].get("contextWindow")` or `available[0].get("model_context_window")`」——同一文件已对 camelCase/snake_case 双读，说明多风格兼容是既有约定而非新发明
  - 既有验收测试: `docs/system/workspace/scripts/tests/test-freely-session-rotation:657`「grep -q 'previous_context_ratio: 0.8000'」——ratio 文件是轮转输入，恒空即轮转失效
  - 平台原始证据: Gitee IL1N4M 正文实测 qoder `session/prompt` 返回 `{"inputTokens":0,"outputTokens":0,"totalTokens":0,"cachedReadTokens":0,"cachedWriteTokens":0}`
- 判定（五选一，必须给证据）: **实现不完整**。多来源兼容的意图存在（注释 + models 双读），但 usage 键解析只覆盖 snake_case/OpenAI 两族；camelCase 族无任何读取路径，导致 `_track_context_ratio` 在 `total_tokens<=0` 时直接 return，`[CACHE]` 走估算兜底。
- 与既有断言的冲突: 无。现有断言（snake_case 工具统计不变、无 usage 时走估算）全部保留；本变更是补全解析面，不改变 ratio 的消费语义。
- 影响面: `runtime/acp-bridge.py`（ratio 写入路径）、`runtime/run-acp-prompt.py`（`[CACHE]` 证据行）、新增 `runtime/acp_usage.py`（唯一真源）、新增单测 + unit wrapper；不触及 `freely` 的 jsonl token_count 路径（另一数据源，见非目标）。

## 0.1 全局适配反思（四问）
- Q1 类别: 流程能力（运行时会话轮转的观测真源补全）。
- Q2 职责边界: `_track_context_ratio` 拥有「ratio 写入」判定；`run-acp-prompt.py` 拥有「[CACHE] 证据」；两者共享「usage 键名 → 规范键」的解析职责。最终判定权归新增的 `acp_usage.normalize_usage` 单一真源，不在两个调用点各自维护别名表。
- Q3 结构性冲突: 否。按字面实现只是把已有两处硬编码读取改为共用规范化器，不会要求「每工具一套配置」或「每次读取都走 registry」这类反设计；registry `usage.field_map` 属于能力面扩展，另案再议。
- Q4 门禁失配: 现有门禁不测 usage 键名维度（runtime-red-gate 只要求 core-runtime 改动带 unit/ 函数级测试）。本轮补 `docs/system/workspace/scripts/tests/unit/t-acp-usage-field-names-01.sh` + 独立 pytest 风格脚本，测试维度与会话轮转真源对齐；不放宽任何既有门禁。

## Input
- 来源：Gitee issue `IL1N4M` / GitHub #5195（raw-20261209T080930Z），severity P1，kind fix，primary_platform=gitee。
- 现象：ACP `session/prompt` 的 `usage` 字段名被硬编码按 snake_case 读取；返回 camelCase 的实现（实测 qoder）使 total/cache/context 统计静默归零。

## Problem
- `acp-bridge._track_context_ratio()` 只用 `total_tokens` / `model_context_window`，camelCase 下 `total_tokens=0` 直接 return，ratio 标记文件永不写入。
- `run-acp-prompt.send_prompt()` 的 `[CACHE]` 行只读 snake_case + OpenAI 风格，camelCase 下 input/output/cache 全 0，只剩字节估算兜底。
- 后果：`CONTEXT_WARN_RATIO` / `CONTEXT_ROTATE_RATIO` / `ROTATE_ON_CONTEXT_COMPACTED` 对这类工具不生效，会话可能撞上下文上限；`[CACHE]` 证据掩盖真实缓存行为。

## Brainstorm

### Option A: 共享规范化器 `acp_usage.py`（多命名风格别名表）
- 新增 `runtime/acp_usage.py`：`USAGE_ALIASES` 覆盖 snake_case / OpenAI / camelCase 三族；`normalize_usage()` 返回规范键；`get_usage_int()` 按序取首个非零整数。
- bridge 与 client 都改为读规范键；total 缺失时用 input+output 推导。
- 优点：单一真源、两处调用点零重复；兼容族可被单测穷举；不新增配置面（避免与 IL1N3V「registry 死配置」同型）。
- 缺点：新增一个运行时模块，需保证打包/导入路径稳定。

### Option B: registry 增加 `usage.field_map`，运行时按工具声明读取
- 每个工具在 `tool-registry.toml` 声明自己的 usage 键名；运行时查 registry。
- 优点：可表达任意新风格，配置即能力。
- 缺点：引入第二套真源与验证责任；未声明的工具仍要回退别名表，等于 A + 配置面；且当前 registry 已有「声明了但运行时零读取」的前车之鉴（open issue IL1N3V），新增死配置风险高。

### Option C: 仅在两处读取点各自补 camelCase 候选（raw 的「最低方案」）
- 不新增模块，两个文件各加一行 `or usage.get("totalTokens")` 之类。
- 优点：改动面最小。
- 缺点：两份别名表必然漂移；后续新增命名风格要改两处；无法一处穷举测试。

## Decision: Option A
- 以 `acp_usage.py` 作为 usage 键名的唯一真源；bridge 与 client 共用。
- 保留既有 snake_case/OpenAI 语义：`normalize_usage` 对已知键逐个按别名序取首个非零值，全部缺失时返回全 0，调用点行为与现状一致（bridge 仍 return，client 仍走字节估算）。
- total 缺失（0）时用 input+output 推导，保证 camelCase 工具即使不返回 total 也能写 ratio。
- 非目标：不改 `runtime/freely` 的 jsonl token_count 读取（另一数据源，Claude jsonl 固定 snake_case）；不在本轮引入 registry 配置面（Option B 留作后续能力扩展，需单独 raw 与门禁）。

## Candidate
- candidate_id: C-20261209T080930Z-A
- status: promoted
- milestone: M-20261209T080930Z-A
