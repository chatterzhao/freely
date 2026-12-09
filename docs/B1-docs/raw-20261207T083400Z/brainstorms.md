---
b1_id: B1-20261207T083400Z
phase_state: completed
source_raw: raw-20261207T083400Z
produced_candidate: C-20261207T083400Z-A
created_at: 2026-12-07
---
# B1_IBM: test-gate 上游对齐检查
## 0. 设计意图审计
关键词：test-gate run / upstream / ahead-behind / LAWS.md:75 / check_rebase_integrity。
分层：bin/test-gate:58 直接跑测试；pr-merge-guarded fetch 在合并阶段；wt-close 事后校验。
矛盾：唯一测试入口不检测上游，证据可绑定过期 HEAD。
锚点：LAWS.md:75（提升前对齐上游并重新验证）、check_rebase_integrity 引导风格。
判定：实现不完整（缺少前置检测）。
## 0.1 四问
Q1 测试证据完整性；Q2 与 test-gate / 上游对齐共享，test-gate 拥有“能否跑测试”判定；Q3 无反设计；Q4 需 fail-closed 而非 waiver。
## Decision: 加只读 fail-closed 前置检查，只检测与引导，不自动合并/rebase。
## Candidate
- candidate_id: C-20261207T083400Z-A
- status: promoted
- milestone: M-20261207T083400Z-A
