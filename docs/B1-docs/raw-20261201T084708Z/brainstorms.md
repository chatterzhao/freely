---
b1_id: B1-20261201T084708Z
phase_state: completed
source_raw: raw-20261201T084708Z
produced_candidate: C-20261201T084708Z-A
created_at: 2026-12-01
---
# B1_IBM: sync-tooling 在 worker 工位 PROJECT_ROOT unbound
## 0. 设计意图审计
- 关键词族：sync_project_tooling_from_source / PROJECT_ROOT / AF_UNIX。
- 二元决策：继续——证据 https://gitee.com/zhaoquan/freely/issues/IKZEEH ：worker 工位 sync-tooling 报 unbound，Windows 无 AF_UNIX。
- 外部锚点：issue 原文「PROJECT_ROOT unbound」；源码 5 处直接插值。
- 判定：实现未完成。
## Decision: sync 函数内 PROJECT_ROOT 统一用 ${PROJECT_ROOT:-$source_project} 安全展开。
## Candidate
- candidate_id: C-20261201T084708Z-A
- status: promoted
- milestone: M-20261201T084708Z-A
