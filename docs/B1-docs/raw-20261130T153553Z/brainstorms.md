---
b1_id: B1-20261130T153553Z
phase_state: completed
source_raw: raw-20261130T153553Z
produced_candidate: C-20261130T153553Z-A
created_at: 2026-11-30
---
# B1_IBM: sync-tooling worker 工位 PROJECT_ROOT unbound
## 0. 设计意图审计
- 关键词族：cmd_sync_tooling → runtime/freely:21678；agent_next_free_and_assign('${PROJECT_ROOT}') → :6247；agent_assign → :6291。
- 三类分层：当前实现（入口不导出 PROJECT_ROOT）/ 历史局部（worker assign 直接插值）/ 权威（set -u 安全展开 + 入口绑定）。
- 二元决策：继续——证据 https://gitee.com/zhaoquan/freely/issues/IKZ4XQ ：worker 工位 sync-tooling 报 unbound variable。
- 外部锚点：issue 原文「line 6251: PROJECT_ROOT: unbound variable」；源码实际插值点。
- 判定：bug（入口未绑定 + 非安全展开）。
## 0.1 四问
Q1 流程能力；Q2 sync-tooling 入口拥有项目绑定；Q3 无反设计；Q4 不绕过门禁，仅补绑定与安全展开。
## Decision: cmd_sync_tooling 导出 PROJECT_ROOT；worker assign 用 ${PROJECT_ROOT:-$source_project}。
## Candidate
- candidate_id: C-20261130T153553Z-A
- status: promoted
- milestone: M-20261130T153553Z-A
