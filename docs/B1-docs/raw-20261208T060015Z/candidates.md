---
candidate_id: C-20261208T060015Z-A
status: promoted
source_raw: raw-20261208T060015Z
created_at: 2026-12-08
milestone: M-20261208T060015Z-A
---
## C-20261208T060015Z-A: 修复 CI_CORE 红灯
- candidate_format_version: v2
- title: 修 4 个预存失败 + 4 个新回归 + 2 个环境/基线假设，CI_CORE 全绿
- milestone: M-20261208T060015Z-A
- status: promoted
- promoted_issue_id: I-20261208T060015Z-A
- promoted_issue_path: docs/B2-docs/gate/ci-core-red-lights/raw-20261208T060015Z/issues/I-20261208T060015Z-A.md
- design_verdict: 实现不完整（测试漂移）
- anchor_refs: raw issue 4 失败根因, test-all --ci, 各测试注释
- decision_reason: CI 红灯阻断所有后续合并；只修测试隔离/假设，不弱化业务门禁。
- next_action: RED→dev→GREEN→PR。
- revisit_trigger: CI_CORE 测试集或 harness 契约变更。
- non_goals: 不放宽业务门禁；不改业务实现语义；不删测试（skip 仅限平台权限事实）。
- acceptance_criteria:
  - AC-1: bin/test-all --ci 全绿（80 ok, 0 failed）。
  - AC-2: 4 个预存失败修复或迁移。
  - AC-3: 每个修复带 RED→GREEN 证据。
- promotion_gate: self-review pass。
- open_questions: []
- acceptance_reviews:
  - round: 1
    reviewer: self-review
    mode: inline
    verdict: pass
    summary: 红灯根因清晰，修复均为测试隔离/假设纠正，不放宽业务门禁。
- promoted_issue_id: I-20261208T060015Z-A
- promoted_issue_path: docs/B2-docs/gate/ci-core-red-lights/raw-20261208T060015Z/issues/I-20261208T060015Z-A.md
- milestone: M-20261208T060015Z-A
- session_refs:
  - tool: codebuddy
  - session_id: current
  - jsonl_path: unavailable://session-api
  - role: worker
