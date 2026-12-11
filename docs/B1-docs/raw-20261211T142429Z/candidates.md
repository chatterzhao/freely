---
candidate_id: C-20261211T142429Z-A
status: promoted
source_raw: raw-20261211T142429Z
created_at: 2026-12-11
milestone: M-20261211T142429Z-A
---

## C-20261211T142429Z-A: 能力模型握手判据对齐
- candidate_format_version: v2
- title: harness_config 与 harness_status 共用 handshake_supported
- status: promoted
- design_verdict: 实现未完成
- anchor_refs: harness_config._capabilities; harness_status.capabilities_for; test-hwdevspace-acp-adapter.py
- decision_reason: 消除第二套语义，最小改动
- next_action: B2 → RED → DEV → GREEN → PR
- revisit_trigger: N/A
- acceptance_criteria:
  - handshake_supported=false 时两模型均报 unsupported
  - 支持握手的二进制在两模型均 satisfied
  - 真实 registry hwdevspace 在 harness_config 降级
  - 既有 harness 测试无回归
- promotion_gate: RED→GREEN 单测通过
- open_questions: []
- acceptance_reviews:
  - reviewer: self-B1
  - mode: plan-subagent
  - summary: 复用单一 registry 判据
  - verdict: pass
- promoted_issue_id: I-20261211T142429Z-A
- promoted_issue_path: docs/B2-docs/acp/harness-capability-model-alignment/raw-20261211T142429Z/issues/I-20261211T142429Z-A.md
- milestone: M-20261211T142429Z-A
- session_refs: []
