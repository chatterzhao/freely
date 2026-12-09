---
b1_id: B1-20261208T152157Z
phase_state: completed
source_raw: raw-20261208T152157Z
produced_candidate: C-20261208T152157Z-A
created_at: 2026-12-08
---
# B1_IBM: 专职 pr-merge lane 调度

## 0. 设计意图审计
关键词：`loop stop_after` / `merge lane` / `doing 认领` / `超时接管` → raw 正文；`wt-adopt-pr --take-over` 已存在。
锚点：Gitee IL1FQI 原文；GitHub #（同 raw）；`bin/wt-adopt-pr` 已合入（raw-20261208T124327Z）。
判定：实现缺失（config 无 stop_after；无 merge lane 发现/认领逻辑）。
- 二元决策：继续（新增 `[workflow] stop_after` 配置 + `merge_lane.py` 纯函数核心：PR 分类为 pickup/skip/takeover_eligible；不放宽门禁，接管仍走 wt-adopt-pr --take-over --reason）。证据：平台原文与 wt-adopt-pr 现有实现。无其它 issue 覆盖。
## 0.1 四问
Q1 与 wt-adopt-pr 一致；Q2 不放宽门禁；Q3 无降级；Q4 无第二真源（复用 doing 标签语义）。
## Decision: 最小可验证 merge lane 核心
## Candidate
- candidate_id: C-20261208T152157Z-A
- status: promoted
- milestone: M-20261208T152157Z-A
