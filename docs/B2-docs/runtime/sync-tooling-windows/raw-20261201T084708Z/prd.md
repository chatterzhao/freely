# PRD: sync-tooling 变量安全
## Goal
worker 工位 sync-tooling 不再因 PROJECT_ROOT unbound 失败。
## 实现方案
sync 函数内统一 ${PROJECT_ROOT:-$source_project}。
## Dev-Loop Handoff
RED→实现→GREEN→PR。
