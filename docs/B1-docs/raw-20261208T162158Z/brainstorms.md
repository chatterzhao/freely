---
b1_id: B1-20261208T162158Z
phase_state: completed
source_raw: raw-20261208T162158Z
produced_candidate: C-20261208T162158Z-A
created_at: 2026-12-08
---
# B1_IBM: freely-db daemon 随发起命令被 SIGTERM
## 0. 设计意图审计
- 关键词族：freely_db_manager.py start --foreground / `&` / disown / setsid。
- 二元决策：继续——证据 https://gitee.com/zhaoquan/freely/issues/IL06N6 ：daemon 随发起工具退出被 SIGTERM 致 db_unavailable。
- 外部锚点：issue 原文「没有 setsid/独立会话」；源码两处启动点逐字命中。
- 判定：实现未完成（进程生命周期）。
## Decision: 两处 daemon 启动改用 setsid 脱离会话，无 setsid 时保留原回退。
## Candidate
- candidate_id: C-20261208T162158Z-A
- status: promoted
- milestone: M-20261208T162158Z-A
