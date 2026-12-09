# PRD: 清理废弃脚本
## Goal
仓库无死文件与 .githooks 副本，新增即被 lint 拦截。
## 实现方案
删除无引用 .bak.py；check_stale_artifacts.sh + freely check-stale-artifacts。
## Dev-Loop Handoff
RED→实现→GREEN→PR。
