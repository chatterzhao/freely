# PRD: runtime start/stop 未初始化局部变量修复

## Goal

让 `freely start` 与 `freely daemon stop` 在特定分支（skip continuity / 无 pid 文件）不再因 `set -u` 未绑定局部变量而崩溃，同时完整保留 strict mode 的 fail-fast 契约与原有进程语义。

## Why Now

P1 raw issue：真实使用中 `freely start` 拉起 daemon 后主进程立即退出、`freely daemon stop` 报 `watchdog_candidates: unbound variable`。develop 上已拉到最新实现并确认两处仍存在；这是高频入口命令的硬崩溃，当前值得立即修。

## Product Surface

- 运行面：`docs/system/workspace/scripts/runtime/freely` 中 `manager_runtime_recover_workers_if_needed`、`stop_project_runtime` 两个函数。
- 测试面：新增运行时行为回归测试；既有 daemon / recovery 测试作为不回归基线。
- 治理面：B1/B2 文档、milestones.md、pre-tests 证据。

## Non-Goals

- 不关闭/放宽 strict mode，不用 `|| true` 吞错。
- 不重构 runtime 单文件，不动门禁脚本、`.githooks/`、平台适配器。
- 不处理其它历史 unbound issue（各有独立 raw）。
- 不改变 pid 归属校验与终止顺序。

## Non-Negotiables

- `set -euo pipefail`（runtime/freely:27）必须保持。
- `recovered` 仍以整数 `printf` 返回；stop 仍只终止通过项目归属校验的 pid，去重逻辑不变。
- 修复只能在两个函数的 `local` 声明处补初始化，不改业务分支。
- 必须走完整 B1→B2→RED→dev→GREEN→guarded PR 流程，禁止绕过门禁。

## Context Pack

- 事实：develop 最新 HEAD `f5c1ee507`；`recovered` 声明未初始化（:18367），`skip_continuity_recovery=true` 时 :18509 自增崩溃；`stop_project_runtime`（:22220）三个 `_candidates` 均未初始化，:22281/:22276/:22304 `[[ -n ]]` 引用崩溃。
- 证据：raw issue.md:49-68 的现场日志；B1 brainstorms §0 的广搜与锚点。
- 既有实现：tests/test-freely-daemon-command-semantics、tests/test-freely-manager-runtime-recovery-absorbs-terminal-handoff-followthrough（:125 直接调用 recovery 函数）。
- 前置限制：runtime/freely 约 20K 行已知债务，不在本轮拆分。

## Decomposition Tree

1. 测试设计（pre-tests）→ RED 复现两处崩溃 + bash -n 基线。
2. 最小实现 → 两个 `local` 声明行补初始化。
3. GREEN → 同一套测试全绿、既有回归不退化。
4. 真实 CLI 验证 → 隔离 fixture 上执行 `freely daemon stop` 观察无 unbound。
5. Guarded PR → review → merge → wt-close。

## Prototype Path

最小验证原型：在隔离 fixture 项目上 `source runtime/freely` + `set -euo pipefail`，分别以 `skip_continuity_recovery=true` 调 recovery、以空 pid 目录调 stop；修复前两条命令输出 `unbound variable`，修复后都正常返回。

## Eval Plan

| 面 | environment | evidence | failure signal | failure handling / replay |
|---|---|---|---|---|
| unit | feature-local / test-pre-merge | 两个 sourced probe 的输出与 rc | 输出含 `unbound variable` 或 rc≠0 | 回 dev 补初始化后重跑同一命令 |
| pre-merge focused regression / smoke | test-pre-merge | `bash -n` + 既有 daemon/recovery 测试 | 语法错或既有测试 RED | 回 dev 修正，不绕过门禁 |
| integration | test-pre-merge | 两个函数在同一 sourced 进程中连续调用均正常 | 任一函数仍抛 unbound | 逐变量核对初始化 |
| end-to-end | test-pre-merge → develop | 真实 CLI `freely daemon stop --project <fixture>` 日志 artifact | CLI 输出/日志含 unbound 或 rc≠0 | 保留 artifact，回 feature lane 修复 |
| real-environment | 隔离 fixture（非主管项目） | 真实 CLI 执行记录 | 真实 CLI 崩溃 | 隔离 fixture 复跑，避免影响主管 |
| post-merge integration acceptance | develop | guarded merge receipts + 同命令复跑 | 合并后命令仍崩 | 新 feature lane 修复 |
| post-merge application-native real-environment acceptance | develop + 真实项目 | `freely status` / `daemon status` 正常 | 状态查询异常 | 新 lane 修复 |
| post-merge end-to-end dogfood acceptance | develop runtime | 正常 start/stop 循环 | 出现 unbound | 新 lane 修复 |

本轮为 runtime bug 修复，real-environment / post-merge 面由 AT-005 的 artifact-backed `real_env` 证据承载（真实 `freely daemon stop` 在隔离 fixture 执行）；其余 post-merge 面在合并后由 guarded merge 回执与状态查询覆盖。

## Execution Slices

- S1 测试先行（AT-001..003 RED）→ 独立可验证。
- S2 两行初始化实现 → 独立可回写。
- S3 GREEN + 既有回归（AT-004）→ 独立可验证。
- S4 真实 CLI 证据（AT-005）→ 独立可验证。

## Revisit Triggers

runtime/freely 拆分或 strict mode 契约变化；stop/recovery 路径新增同类未初始化局部变量。

## Dev-Loop Handoff

- owner issue：`I-20261204T130216Z-A`。
- pre-tests：`verification/pre-tests.md`（先 RED 再写代码）。
- 实现文件：`docs/system/workspace/scripts/runtime/freely` 两个函数的 `local` 声明行。
- 下一跳：`freely-test-RED-execution` → `freely-dev-loop-execution`。
