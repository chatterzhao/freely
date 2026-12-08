# PRD: sync-tooling PROJECT_ROOT 绑定
## Goal
非主工位调用 sync-tooling 不再因 PROJECT_ROOT unbound 崩溃。
## 实现方案
cmd_sync_tooling 导出 PROJECT_ROOT；worker assign 路径使用 ${PROJECT_ROOT:-$source_project}。
## Dev-Loop Handoff
RED 契约→实现→GREEN→PR。
