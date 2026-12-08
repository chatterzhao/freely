# PRD: init 同步运行时工具
## Goal
新项目 init 后具备运行时脚本与 bin，doctor 不再 fail-closed。
## 实现方案
tooling sync 增补 bin/scripts/agents 三目录，self-host 跳过。
## Dev-Loop Handoff
RED→实现→GREEN→PR。
