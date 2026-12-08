---
b1_id: B1-20261208T115840Z
phase_state: completed
source_raw: raw-20261208T115840Z
produced_candidate: C-20261208T115840Z-A
created_at: 2026-12-08
---
# B1_IBM: daemon stop 候选 pid set -u 安全初始化

## 0. 设计意图审计
关键词：`watchdog_candidates` / `supervisor_candidates` / `dispatcher_candidates` → `runtime/freely:22224`；`unbound variable` → IL0YDY / I-20261207T034257Z-A。
锚点：IL0YDY 正文「已在工位实测复现 line 22281: watchdog_candidates: unbound variable」；当前 develop 代码 `:22224` 已初始化三变量。
判定：实现已存在但缺治理与回归证据（docs 缺失、平台 issue 仍 open）。
- 二元决策：继续（补回归测试与治理产物，关闭重复登记）。证据：https://gitee.com/zhaoquan/freely/issues/IL0YDY 原文「已在工位实测复现 line 22281: watchdog_candidates: unbound variable」；https://github.com/chatterzhao/freely/issues/4915 同文；当前代码 docs/system/workspace/scripts/runtime/freely:22224 已初始化三变量。无其它 issue 覆盖本回归。
## 0.1 四问
Q1 治理元数据修复；Q2 daemon stop 拥有停止语义；Q3 无反设计；Q4 门禁维度是该变量的初始化断言。
## Decision: 补回归测试固化既有修复
## Candidate
- candidate_id: C-20261208T115840Z-A
- status: promoted
- milestone: M-20261208T115840Z-A
