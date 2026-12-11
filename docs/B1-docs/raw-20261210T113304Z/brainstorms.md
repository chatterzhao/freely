---
b1_id: B1-20261210T113304Z
phase_state: completed
source_raw: raw-20261210T113304Z
source_url: https://gitee.com/zhaoquan/freely/issues/IL1YJO
created_at: 2026-12-10
---

# B1_IBM: harness-status 项目级 ACP overlay（已覆盖，dropped）

## 0. 设计意图审计
- 锚点（证据 URL: https://gitee.com/zhaoquan/freely/issues/IL1YJO）:
  - `harness_status.py:44-58` `load_registry(project)` 经 `tool-registry-query.py::_resolve_registry(..., project=project)` 解析覆盖层。
  - `harness_config.py:33-49` `_registry(project)` 同样复用覆盖解析。
  - commit `9ac45c00d`「fix: forward --project to ACP registry overlay resolution (raw-20261210T120250Z)」——覆盖者。
- 判定: 诉求已被覆盖者实现（不再是 bug）。
- 二元决策: dropped（附覆盖者证据）——覆盖者 commit `9ac45c00d` / raw-20261210T120250Z 已让 harness-status 与 harness_config 复用四层 registry 覆盖解析；本工位实测：临时 project 写 `[customtool]` overlay + agent-table slot 后，`freely harness-status --project <tmp> --json` 报 `tool=customtool known=true satisfied=true`，capabilities 完整（session_new/resume/fork/tools/skills）。原 raw 描述的 known=false 不可复现。
## 0.1 四问
- Q1 治理元数据修复；Q2 两模型共享 registry 真源；Q3 无反设计；Q4 无需改判据，覆盖者已实现。
## Input
- raw-20261210T113304Z: harness-status 忽略项目级 acp-tool-config。
## Problem
- 已被覆盖者实现，无剩余实现面。
## Decision
- dropped，留本地可搜索记录并把证据写到双平台。
