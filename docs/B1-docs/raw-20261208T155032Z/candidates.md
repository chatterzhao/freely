---
candidate_id: C-20261208T155032Z-A
status: promoted
source_raw: raw-20261208T155032Z
created_at: 2026-12-08
milestone: M-20261208T155032Z-A
---
## C-20261208T155032Z-A: self-host hook 同步安全化
- candidate_format_version: v2
- title: 身份短路 + 临时目录原子替换
- milestone: M-20261208T155032Z-A
- status: promoted
- promoted_issue_id: I-20261208T155032Z-A
- promoted_issue_path: docs/B2-docs/runtime/selfhost-init/raw-20261208T155032Z/issues/I-20261208T155032Z-A.md
- design_verdict: bug
- anchor_refs: IL0376, runtime/freely sync_repo_hook_assets_from_source
- decision_reason: 自举时删除源钩子，且拷贝失败会破坏现有钩子。
- next_action: RED→dev→GREEN→PR→merge。
- revisit_trigger: hook 同步策略变更。
- non_goals: 不改 hook 内容；不改其它 init 路径。
- acceptance_criteria:
  - AC-1: source==target 时短路不删。
  - AC-2: 拷贝走临时目录，失败保留现有钩子。
  - AC-3: 契约测试通过。
- promotion_gate: self-review pass。
- open_questions: []
- acceptance_reviews:
  - round: 1
    reviewer: self-review
    mode: inline
    verdict: pass
    summary: 修复破坏性拷贝，无门禁放宽。
- session_refs:
  - tool: codebuddy
  - session_id: current
