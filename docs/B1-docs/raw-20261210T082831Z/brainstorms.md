---
b1_id: B1-20261210T082831Z
phase_state: completed
source_raw: raw-20261210T082831Z
source_url: https://gitee.com/zhaoquan/freely/issues/IL1WKA
produced_candidate: C-20261210T082831Z-A
created_at: 2026-12-10
---

# B1_IBM: init 默认路径未探测/下载 ACP binary

## 0. 设计意图审计
- 锚点（证据 URL: https://gitee.com/zhaoquan/freely/issues/IL1WKA）: `freely` init 的 ACP SDK 预检与 `_init_acp_tool_setup` 同处 `if [[ "$tool_adapter" == "acp" ]]` 守卫；默认解析链 `project_tool_selection_truth`→空→`tool_default_adapter_for_runtime ""`→空→policy→`direct`。
- 判定: 实现未完成（二进制探测与 adapter 决策耦合）。
- 二元决策: 继续（附方向）——证据：默认 init 无任何 ACP 日志且 FREELY_ACP_*_BIN 全空，显式 --tool-adapter acp 时可探测；无覆盖者。方向：SDK 预检保持 ACP-only，二进制探测移出守卫无条件执行。
## 0.1 四问
- Q1 流程能力；Q2 与 adapter policy 共享决策但职责不同（能力探测 vs 选路）；Q3 无反设计；Q4 判据解耦而非放宽。
## Input
- raw-20261210T082831Z: 默认 init 不探测 ACP binary。
## Problem
- adapter 默认值 direct 使 ACP 能力探测不可达。
## Decision
- 解耦：无条件执行 `_init_acp_tool_setup`。
## Candidate
- candidate_id: C-20261210T082831Z-A
- status: promoted
- milestone: M-20261210T082831Z-A
