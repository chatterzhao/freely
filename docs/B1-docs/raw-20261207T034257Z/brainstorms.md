---
b1_id: B1-20261207T034257Z
phase_state: completed
source_raw: raw-20261207T034257Z
source_url: https://github.com/chatterzhao/freely/issues/4915
produced_candidate: C-20261207T034257Z-A
created_at: 2026-12-07
---

# B1_IBM: daemon stop 候选 pid 变量未初始化导致 set -u 崩溃

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉
- 关键词族表（≥3 组；搜 docs/ bin/ .freely/）:
  - 函数/机制名：`stop_project_runtime` / `terminate_pid_with_graceful_wait` → `docs/system/workspace/scripts/runtime/freely:22217-22430`
  - 变量/字段名：`watchdog_candidates` / `dispatcher_candidates` / `supervisor_candidates` → 同文件 `:22220,22247,22257-22260,22281,22298-22309`
  - 命令名：`freely daemon stop` → `bin/freely` 转发 `docs/system/workspace/scripts/runtime/freely` 的 `cmd_daemon`/`stop_project_runtime`
  - 门禁/契约名：`set -euo pipefail`（runtime 模块头 `:6036` 起）、`runtime-start-stop-lifecycle-and-process-leak-governance`
- 怀疑多份文档: 是——除当前实现 `runtime/freely` 外，还有 story 治理文档 `docs/B2-docs/runtime/runtime-start-stop-lifecycle-and-process-leak-governance/` 与 `docs/B2-docs/runtime/daemon/`。历史局部文档只作背景，不能当现状；权威现状是 `runtime/freely` 源码。
- 三类分层表:
  - 当前生效实现: `docs/system/workspace/scripts/runtime/freely:22217-22317`（stop_project_runtime，权重：现状真相）
  - 历史局部文档: `docs/B2-docs/runtime/runtime-start-stop-lifecycle-and-process-leak-governance/*`（权重：仅背景，讲的是进程泄漏，非本 unbound）
  - 当前权威恢复点: 平台 issue #4824 / IL067Y 复现步骤 + `runtime/freely` 源码（权重：当前复现基准）
- 矛盾清单: 无相互冲突的两份实现；唯一事实是源码声明 `local ... watchdog_candidates dispatcher_candidates`（未初始化）却在 `set -u` 下无条件 `[[ -n "$watchdog_candidates" ]]`。
- 二元决策: 继续（附方向）——最小化初始化三个候选变量，不追加功能（runtime freely 为历史债务文件）。

### 外部锚点（引用原文，至少两类）
- 设计文档/源码注释: `docs/system/workspace/scripts/runtime/freely:27`「set -euo pipefail」（stop 运行时启用 `-u`）。
- 现状实现: `docs/system/workspace/scripts/runtime/freely:22220`「local sdir run_dir stop_marker supervisor_candidates sp watchdog_candidates dispatcher_candidates」（只声明不初始化）。
- 触发点: `docs/system/workspace/scripts/runtime/freely:22281`「if [[ -n "$watchdog_candidates" ]]; then」（无 pid 文件时变量从未赋值 → unbound）。
- 既有验收测试: `docs/system/workspace/scripts/tests/test-wt-close-protected-branch-guard` 等均以 `set -u` 为运行前提；本仓 runtime 全部在 `set -euo pipefail` 下执行。
- 复现证据（原文）: GitHub #4824「line 22278: watchdog_candidates: unbound variable」；本工位实测 `line 22281: watchdog_candidates: unbound variable`（已复现，rc=1）。

- 判定（五选一，附证据）: **bug**——`set -u` 下一个只声明未初始化的局部变量在无 pid 文件的最常见路径被无条件引用，必然 unbound。不是设计错误，也非需求缺失。
- 与既有断言的冲突: 无。修复只补初始化，不放宽任何门禁/契约。
- 影响面: 仅 `stop_project_runtime()` 内三个局部候选变量；不改变 stop 语义、不改变对外命令、不追加功能。

## 0.1 全局适配反思（四问）
- Q1 类别: bug 修复（runtime 命令健壮性）。
- Q2 职责边界: `stop_project_runtime` 是唯一在 stop 路径驱动 watchdog/dispatcher/supervisor 进程回收的真源；初始化变量属其内部职责，不与其它机制重叠。
- Q3 结构性冲突: 无。按字面修复不会引出反设计。
- Q4 门禁失配: 无。门禁测的是 phase/证据/契约；本轮只补 `set -u` 安全性。

## Input
- raw issue `raw-20261207T034257Z`（GitHub #4915 / Gitee IL0Y7S，P2，primary=github），镜像自外部 #4824 / IL067Y。
- 覆盖域：`stop_project_runtime()` 的三个候选 pid 变量（watchdog/dispatcher/supervisor）在无 pid 文件时的 `set -u` 安全性。

## Problem
- `freely daemon stop` 在没有任何 watchdog/dispatcher/supervisor pid 文件的常见情况下报 `unbound variable` 并中断，stop 流程无法完成。

## Brainstorm
### Option A: 初始化三个候选变量为空串
- 做法：`local ... supervisor_candidates="" watchdog_candidates="" dispatcher_candidates=""`。
- 优点：最小、零副作用、set -u 安全；不改变任何行为语义（空串等价于"未发现候选"）。
- 代价：无。

### Option B: 引用处加 `${var:-}` 默认值
- 做法：把 `[[ -n "$watchdog_candidates" ]]` 改成 `${watchdog_candidates:-}`。
- 代价：需改多处（watchdog/dispatcher/supervisor 各 1-2 处），分散且易漏；不解决"声明未初始化"的根因。

### Option C: 用 `declare -a` 数组
- 做法：改成数组并 `"${arr[@]}"`。
- 代价：改动面大（bash 3.2 兼容陷阱，见项目既有注释），与"最小化"原则冲突。→ 否决。

## Decision: Option A
- 理由：一处初始化即可覆盖三变量全部引用点，最小且 set -u 语义正确；符合"runtime freely 修复最小化、不追加新功能"。

## Candidate
- candidate_id: C-20261207T034257Z-A
- status: promoted
- milestone: M-20261207T034257Z-A
