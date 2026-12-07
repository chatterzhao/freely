---
b1_id: B1-20261207T070858Z
phase_state: completed
source_raw: raw-20261207T070858Z
produced_candidate: C-20261207T070858Z-A
created_at: 2026-12-07
---
# B1_IBM: doing 认领标签生命周期
## 0. 设计意图审计
关键词：claim-doing / release-doing / canonical_projection / _gitee_update / raw_reconciliation。
分层：wt-create:428 打标签；wt-close:_release_doing_readonly 释放；pr-merge-guarded batch 关闭；adapter 投影比较 labels。
矛盾：GitHub update 重写 labels 去掉 doing，Gitee update 不写 labels 保留 doing → 两平台结构性分叉；关闭点在 release 之前。
锚点：raw issue 根因分析；platform-adapter.py release-doing；raw_reconciliation canonical_projection「phase/* 排除」。
判定：实现不完整（认领标签生命周期未与关闭点绑定、标签写路径不对称）。
## 0.1 四问
Q1 认领状态治理；Q2 与 claim-doing/issue-sync 共享，canonical_projection 负责比较维度；Q3 无反设计；Q4 比较维度需排除认领噪声但保留显式释放。
## Decision: 三处修复——投影排除 doing、Gitee update 写 labels、关闭成功即释放 doing。
## Candidate
- candidate_id: C-20261207T070858Z-A
- status: promoted
- milestone: M-20261207T070858Z-A
