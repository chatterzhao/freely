---
b1_id: B1-20261211T142429Z
phase_state: completed
source_raw: raw-20261211T142429Z
source_url: https://gitee.com/zhaoquan/freely/issues/IL28N9
produced_candidate: C-20261211T142429Z-A
created_at: 2026-12-11
---

# B1_IBM: harness_config 第二套能力模型未对齐

## 0. 设计意图审计
- 锚点（证据 URL: https://gitee.com/zhaoquan/freely/issues/IL28N9）: `harness_status.capabilities_for()` 尊重 acp.handshake_supported=false；`harness_config._capabilities()` 仍只按 launch_kinds 声明判定；`test-hwdevspace-acp-adapter.py` AT-002/AT-003 断言旧语义。
- 判定: 实现未完成（第二套语义分叉）。
- 二元决策: 继续（附方向）——证据：同一 slot 在 harness_status 报 unsatisfied、harness_config 报 satisfied，harness_select validate 可误委派；无覆盖者（既有 issue 只处理桥握手与 PR 角色）。方向：两模型共用 handshake_supported 判据。
## 0.1 四问
- Q1 治理元数据修复；Q2 两模型共享 registry 真源；Q3 无反设计；Q4 判据模型对齐，不绕过门禁。
## Input
- raw-20261211T142429Z: harness_config 未读 handshake_supported，hwdevspace 仍报 satisfied。
## Problem
- 两个能力模型对同一 slot 给出相反结论。
## Decision
- harness_config._capabilities 尊重 handshake_supported=false 并同步旧测试断言。
## Candidate
- candidate_id: C-20261211T142429Z-A
- status: promoted
- milestone: M-20261211T142429Z-A
