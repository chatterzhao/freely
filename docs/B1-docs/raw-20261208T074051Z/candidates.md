---
candidate_id: C-20261208T074051Z-A
status: absorbed
source_raw: raw-20261208T074051Z
created_at: 2026-12-08
milestone: M-20261208T074051Z-A
---
## C-20261208T074051Z-A: raw 关单 B1 终态门禁
- candidate_format_version: v2
- title: 新增 assert_legal_raw_close 并接入 5 个关单点
- milestone: M-20261208T074051Z-A
- status: absorbed
- absorbed_into: I-20261208T074051Z-A
- promoted_issue_id: I-20261208T074051Z-A
- promoted_issue_path: docs/B2-docs/gate/raw-closeout-b1-gate/raw-20261208T074051Z/issues/I-20261208T074051Z-A.md
- design_verdict: 实现不完整（关单旁路）
- anchor_refs: raw issue 5 接入点, raw_metadata_contract, B1 SKILL §0, raw-20261125T071429Z
- decision_reason: 无 B1 记录无法重建关单理由；fail-closed 门禁比平台评论更 durable。
- next_action: RED→dev→GREEN→PR。
- revisit_trigger: 关单路径或 B1 元数据契约变更。
- non_goals: 不回填 raw-20261208T060346Z；不改 raw_metadata_contract 约束；不改 reason 映射。
- acceptance_criteria:
  - AC-1: 新增只读 assert_legal_raw_close，未提交/B1 缺失/证据不足均 fail-closed。
  - AC-2: 5 个接入点全部接入（close_dropped/close_issue_by_raw_key/close_platforms/promote-finalize/wt-close --force）。
  - AC-3: 拒绝文案含理由+收益+修复路径+skill 指针。
  - AC-4: close-orphans 显式豁免且写明理由；B1 skill 加收益引导。
- promotion_gate: self-review pass。
- open_questions: []
- acceptance_reviews:
  - round: 1
    reviewer: self-review
    mode: inline
    verdict: pass
    summary: 旁路根因清晰，5 接入点齐全，close-orphans 显式豁免。
- promoted_issue_id: I-20261208T074051Z-A
- promoted_issue_path: docs/B2-docs/gate/raw-closeout-b1-gate/raw-20261208T074051Z/issues/I-20261208T074051Z-A.md
- milestone: M-20261208T074051Z-A
- session_refs:
  - tool: codebuddy
  - session_id: current
  - jsonl_path: unavailable://session-api
  - role: worker
