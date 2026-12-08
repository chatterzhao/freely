---
candidate_id: C-20261104T080033Z-A
status: promoted
source_raw: raw-20261104T080033Z
created_at: 2026-11-04
milestone: M-20261104T080033Z-A
---

## C-20261104T080033Z-A: A2A 文档与实现对齐

- candidate_format_version: v2
- title: A2A 设计文档与实现状态对齐
- status: promoted
- design_verdict: bug（文档与实现漂移）
- anchor_refs:
  - docs/system/workspace/a2a/protocol-design.md:250-258「实现状态清单」
  - docs/system/workspace/a2a/exit-kind-mapping.md:5「旧 exit_kind 已废弃」
  - .gitee-ci.yml「bash bin/test-all --ci」
- decision_reason: 以代码为准更新实现状态；Agent Card schema 拆出机器可读文件；补契约测试防止文档再次漂移。
- next_action: B2 物化 I-* → RED 契约测试 → dev 文档与 schema → GREEN → PR 门禁。
- revisit_trigger: runtime A2A 符号重命名或 schema 字段变更时重新校验。
- acceptance_criteria:
  - protocol-design.md 实现状态项与代码符号一致且可被测试校验
  - agent-card-schema 有独立 JSON schema 文件且通过校验
  - exit_kind 文档声明与 runtime 内部参数语义不冲突
- promotion_gate: B1 §0 广搜/锚点/二元决策完成
- open_questions: []
- acceptance_reviews:
  - reviewer: self-b1-audit
  - mode: plan-review
  - summary: 以 runtime 代码为锚点复核文档漂移，判定为文档 bug，不改实现。
  - verdict: pass
- promoted_issue_id: I-20261104T080033Z-A
- promoted_issue_path: docs/B2-docs/a2a/protocol-health/raw-20261104T080033Z/issues/I-20261104T080033Z-A.md
- milestone: M-20261104T080033Z-A
- session_refs:
  - tool: codebuddy
  - session_id: unavailable://current-session
  - role: worker
