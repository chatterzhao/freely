---
candidate_id: C-20261204T115207Z-A
status: promoted
source_raw: raw-20261204T115207Z
created_at: 2026-12-04
milestone: M-20261204T115207Z-A
---
## C-20261204T115207Z-A: 固定 UTF-8 输出
- candidate_format_version: v2
- title: promote-finalize 收口评论 UTF-8 稳定输出
- status: promoted
- design_verdict: 实现不完整
- anchor_refs: raw 正文；frontmatter_contract_cli.py UTF-8 读取
- decision_reason: GBK 控制台确定性破坏 strict UTF-8 文档。
- next_action: RED→dev→GREEN→PR。
- revisit_trigger: 收口评论生成方式变更。
- non_goals: 不改 raw 文档契约；不改平台写路径。
- acceptance_criteria:
  - AC-1: 子进程固定 PYTHONIOENCODING=utf-8
  - AC-2: 回归测试钉住该设置
- promotion_gate: self-review pass
- open_questions: []
- acceptance_reviews:
  - round: 1
    reviewer: self-review
    mode: inline
    verdict: pass
    summary: 单一根因，修复最小。
- promoted_issue_id: I-20261204T115207Z-A
- promoted_issue_path: docs/B2-docs/gate/promote-finalize-utf8/raw-20261204T115207Z/issues/I-20261204T115207Z-A.md
- milestone: M-20261204T115207Z-A
- session_refs: [{tool: codebuddy, session_id: current, jsonl_path: unavailable://session-api, role: worker}]
