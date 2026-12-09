# PRD: I-20261207T034257Z-A — daemon stop 候选 pid 变量 set -u 安全初始化

## Goal
`freely daemon stop` 在无 watchdog/dispatcher/supervisor 进程（最常见路径）时不再因 `unbound variable` 崩溃，stop 流程稳定完成。

## 实现方案
- 修改 `docs/system/workspace/scripts/runtime/freely::stop_project_runtime` 的局部变量声明，把
  `supervisor_candidates` / `watchdog_candidates` / `dispatcher_candidates` 初始化为空串。
- 把 `${AGENT_AI_TOOL%%-*}` 改为 `${AGENT_AI_TOOL:-}` 再剥离后缀，使 agent-table fallback 在 `set -u` 下可达。
- 语义不变："空串/未设 = 未发现候选/未设工具"，后续 `[[ -n ... ]]` 与循环天然跳过。

## 交付面
- 代码：`docs/system/workspace/scripts/runtime/freely`（仅一行声明改动）。
- 测试：`docs/system/workspace/scripts/tests/test-daemon-stop-candidates-unbound.sh`（新增回归）。

## 边界 / 非目标
- 只修这三个变量；不改 stop 进程回收语义、不改命令签名、不追加功能。
- 不改 `discover_*_pids`、`terminate_pid_with_graceful_wait`。

## Dev-Loop Handoff
- 先跑 RED：在未修复代码上执行回归测试，期望命中 `unbound variable`。
- 再实现：初始化三变量。
- 再跑 GREEN：回归测试输出 `OK: daemon stop exited without unbound variable`。
- 交付 test-pre-merge 工位执行 pre-tests.md 全部用例。
