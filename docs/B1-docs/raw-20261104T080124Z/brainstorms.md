---
b1_id: B1-20261104T080124Z
phase_state: completed
source_raw: raw-20261104T080124Z
produced_candidate: C-20261104T080124Z-A
created_at: 2026-11-04
---
# B1_IBM: Tauri Probe 定位与桥接契约
## 0. 设计意图审计
- 关键词族：src-tauri / frontend_probe_v0 / bridge manifest → check_probe_bridge.py；PROJECT_INTENT GUI 段。
- 三类分层：当前实现（三份桥接契约副本）/ 历史局部（PROJECT_INTENT 只说 GUI 是可选壳）/ 权威（意图文档 + 单一 schema + checker）。
- 二元决策：继续——证据 https://gitee.com/zhaoquan/freely/issues/IKSWBO ：Probe 定位不清、三份副本漂移。
- 外部锚点：issue 原文「桥接契约三份副本，TS 侧无校验」；三文件逐字存在。
- 判定：实现未完成（定位缺失 + 契约三副本）。
## 0.1 四问
Q1 产品架构；Q2 PROJECT_INTENT 拥有定位，schema 拥有契约；Q3 无反设计；Q4 不绕过门禁，新增一致性检查。
## Decision: 保留 Probe 为诊断/GUI 前身；PROJECT_INTENT 补定位；单一 schema + freely check-probe-bridge。
## Candidate
- candidate_id: C-20261104T080124Z-A
- status: promoted
- milestone: M-20261104T080124Z-A
