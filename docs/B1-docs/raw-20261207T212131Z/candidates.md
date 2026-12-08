---
candidate_id: C-20261207T212131Z-A
status: promoted
source_raw: raw-20261207T212131Z
created_at: 2026-12-08
milestone: M-20261207T212131Z-A
---
## C-20261207T212131Z-A: 用已知 platform_ids 直查替代全量枚举
- candidate_format_version: v2
- title: reconcile 与 title normalize 走已知 id 直查
- milestone: M-20261207T212131Z-A
- status: promoted
- promoted_issue_id: I-20261207T212131Z-A
- promoted_issue_path: docs/B2-docs/platform/gitee-search-known-id/raw-20261207T212131Z/issues/I-20261207T212131Z-A.md
- design_verdict: 实现不完整
- anchor_refs: platform-adapter.py:897, raw_title_normalize.py:90, worktree-common.sh:328
- decision_reason: 已知 id 一次 fetch，避免网络抖动下 20 页枚举；无记录回退保持语义。
- next_action: RED→dev→GREEN→PR。
- revisit_trigger: platform_ids 契约或 Gitee 搜索能力变化。
- non_goals: 不改 missing/unknown 语义；不改 Gitee 全量枚举兜底。
- acceptance_criteria:
  - AC-1: read_local_platform_ids 从本地 raw 读已知 id。
  - AC-2: _discover_one 有已知 id 时直查，不触发全量 search。
  - AC-3: title normalize 有 raw_key 时用已知 id，不全量 list。
  - AC-4: 无已知 id 时回退原路径；既有 adapter 测试不回归。
- promotion_gate: self-review pass。
- open_questions: []
- acceptance_reviews:
  - round: 1
    reviewer: self-review
    mode: inline
    verdict: pass
    summary: 缺口真实，复用既有 platform_ids 先例。
- promoted_issue_id: I-20261207T212131Z-A
- promoted_issue_path: docs/B2-docs/platform/gitee-search-known-id/raw-20261207T212131Z/issues/I-20261207T212131Z-A.md
- milestone: M-20261207T212131Z-A
- session_refs:
  - tool: codebuddy
  - session_id: current
  - jsonl_path: unavailable://session-api
  - role: worker
