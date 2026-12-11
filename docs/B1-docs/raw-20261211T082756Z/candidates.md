# Candidates

## C-20261211T082756Z-A: wt-create 分叉门禁按平台角色

- candidate_format_version: v2
- title: wt-create 只比代码远端 develop
- status: promoted
- design_verdict: bug（门禁口径错误）
- anchor_refs:
  - docs/system/workspace/scripts/worktree/wt-create（硬编码比较）
  - docs/system/workspace/scripts/runtime/platform-roles.sh（code remotes）
- decision_reason: intake 平台不参与代码同步，develop 落后不应阻断工位创建
- next_action: B2 物化 I-20261211T082756Z-A + REGEX/functional RED/GREEN
- revisit_trigger: N/A
- acceptance_criteria:
  - wt-create 使用 freely_platform_code_remotes
  - 不再硬编码 fetch github/develop 比较
  - code remotes 内不一致仍拒绝
- promotion_gate: B1 判定继续
- open_questions: []
- promoted_issue_id: I-20261211T082756Z-A
- promoted_issue_path: docs/B2-docs/runtime/wt-create-platform-roles/raw-20261211T082756Z/issues/I-20261211T082756Z-A.md
- milestone: M-20261211T082756Z-A
- session_refs: []
