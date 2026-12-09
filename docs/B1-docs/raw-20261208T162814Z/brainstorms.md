---
b1_id: B1-20261208T162814Z
phase_state: completed
source_raw: raw-20261208T162814Z
produced_candidate: C-20261208T162814Z-A
created_at: 2026-12-08
---
# B1_IBM: db socket 按 project 路径哈希
## 0. 设计意图审计
- 关键词族：_socket_path / _short_hash / worktree / db_unavailable。
- 二元决策：继续——证据 https://gitee.com/zhaoquan/freely/issues/IL06N5 ：不同 worktree 各有 socket，客户端找不到在服 daemon。
- 外部锚点：issue 原文「socket 按 project 绝对路径哈希」；源码 _short_hash 逐字命中。
- 判定：实现未完成。
## Decision: 用 git --git-common-dir 把 worktree 锚到主仓根，socket/pid 共用同一哈希。
## Candidate
- candidate_id: C-20261208T162814Z-A
- status: promoted
- milestone: M-20261208T162814Z-A
