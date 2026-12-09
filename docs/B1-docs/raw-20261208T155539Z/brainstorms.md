---
b1_id: B1-20261208T155539Z
phase_state: completed
source_raw: raw-20261208T155539Z
produced_candidate: C-20261208T155539Z-A
created_at: 2026-12-08
---
# B1_IBM: doctor 源码模式 install_state 豁免

## 0. 设计意图审计
关键词：`install_state: MISMATCH` / `versions/latest` → `install_state.py::check_state`；源码模式 → bin/freely 非 symlink。
锚点：Gitee IL03NV 原文「dev git checkout 后 doctor 报 install_state MISMATCH（versions/latest 悬空），源码模式应豁免」；`check_state` 现有 fail-closed 逻辑。
判定：实现缺失（源码模式误判）。
- 二元决策：继续（check_state 检测 bin/freely 非 symlink 且在项目内 → mode=source，返回 ok）。证据：平台原文；install_state.py 现有代码。无其它 issue 覆盖。
## 0.1 四问
Q1 与 fail-closed 语义一致（安装模式仍严格）；Q2 不放宽安装模式门禁；Q3 无降级；Q4 无第二真源。
## Decision: 源码模式豁免 installed-state 检查
## Candidate
- candidate_id: C-20261208T155539Z-A
- status: promoted
- milestone: M-20261208T155539Z-A
