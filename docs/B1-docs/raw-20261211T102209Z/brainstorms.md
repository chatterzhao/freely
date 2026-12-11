---
b1_id: B1-20261211T102209Z
phase_state: completed
source_raw: raw-20261211T102209Z
source_url: https://gitee.com/zhaoquan/freely/issues/IL27LV
produced_candidate: C-20261211T102209Z-A
created_at: 2026-12-11
---

# B1_IBM: DB RPC socket 缺失时诊断误导

## 0. 设计意图审计
- 锚点（证据 URL: https://gitee.com/zhaoquan/freely/issues/IL27LV）: `agent_working.py` 通过 `/tmp/freely-db-<hash>.sock` RPC 读绑定；`freely` agent-table 身份失败时原指引「配置 agent-table 并放置凭据」；harness-status 全绿但委派不可用。
- 判定: 实现未完成（诊断层未区分 daemon 未启动与 slot 未配置）。
- 二元决策: 继续（附方向）——证据：socket 缺失导致 rows_unreadable，原指引与真实根因不符；无覆盖者。方向：doctor 显式报 db_rpc_socket 状态，身份失败时按 socket 缺失给出「先启动 daemon」指引。
## 0.1 四问
- Q1 治理元数据/诊断修复；Q2 复用 agent_working._socket_path 单一真源；Q3 无反设计；Q4 不改 ACP 回退与门禁，仅补诊断。
## Input / Problem / Decision
- 仅修诊断与指引，不改回退行为与门禁判定。
## Candidate
- candidate_id: C-20261211T102209Z-A
- status: promoted
- milestone: M-20261211T102209Z-A
