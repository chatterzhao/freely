# PRD: clean 态收敛双平台 develop

## Goal
让 `freely develop-push attempt` 在 followthrough clean 态下也能修复纯快进式平台漂移，避免 wt-create 死锁。

## 方案
在 clean/not_applicable 分支：fetch 所有远端 → 找最大祖先 winner → 快进本地 → 推送落后平台；非祖先分叉不动。

## Dev-Loop Handoff
- 唯一改动面：`cmd_develop_push` 的 clean 分支。
- pre-tests 定义 RED（无 platform_sync 输出、远端不收敛）→ GREEN（收敛）。
