---
b1_id: B1-20261211T154406Z
phase_state: completed
source_raw: raw-20261211T154406Z
source_url: https://gitee.com/zhaoquan/freely/issues/IL28ZB
produced_candidate: C-20261211T154406Z-A
created_at: 2026-12-11
---

# B1_IBM: 全新项目 init 因 agent-table raw_key 假设 fail-closed

## 0. 设计意图审计
- 锚点（证据 URL: https://gitee.com/zhaoquan/freely/issues/IL28ZB）: `tooling-sync.sh:67-71` 基线对无 raw_key 目标 fail-closed；`freely:13497-13501` worker launch 同样守卫；raw 复现：全新项目路径无时间戳，bin/scripts/agents 已同步但 init 失败。
- 判定: 实现未完成（init 与 worker-launch 两种上下文共用同一假设）。
- 二元决策: 继续（附方向）——证据：init 场景无 worktree 可绑定，fail-closed 把新项目 bootstrap 卡死；无覆盖者。方向：init 的 tooling-sync 在无 raw_key 时跳过 worker 绑定并记 log_info，worker-launch 守卫保持。
## 0.1 四问
- Q1 流程能力；Q2 与 agent_working 工作树绑定共享职责，但 init 不绑定；Q3 无反设计；Q4 区分上下文判据，不绕过门禁。
## Input / Problem / Decision
- 全新项目 init 不应要求路径含 raw_key；仅跳过绑定，不影响 hook 同步与 config 加载。
## Candidate
- candidate_id: C-20261211T154406Z-A
- status: promoted
- milestone: M-20261211T154406Z-A
