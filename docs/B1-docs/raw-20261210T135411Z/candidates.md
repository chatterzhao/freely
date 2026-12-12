# Candidates

## C-20261210T135411Z-A: PR gate unknown→debt

- candidate_format_version: v2
- title: pr-merge PR gate 区分 unknown 与 confirmed-absence
- status: promoted
- decision_reason: intake 不可达时 adapter exit1 被折叠为 no PR，阻断已验证合并。
- next_action: B2 物化 I-* → RED → 实现 → GREEN → PR 生命周期
- revisit_trigger: 若 adapter 退出码契约变更，需重审。
- acceptance_criteria:
  - pr_gate_decision.decide 契约：0+found=pass，2=block，1=debt_continue
  - pr-merge-guarded 在 debt_continue 时记 sync-debt 并继续
  - adapter fail-closed 且 gitee PR 在 github 不可达时仍被发现
- promotion_gate: B1 判定继续；根因实证；无覆盖者。
- design_verdict: bug（unknown 当 absence）
- anchor_refs:
  - docs/system/workspace/scripts/worktree/pr-merge-guarded
  - docs/system/workspace/scripts/sync/platform-adapter.py pr_open_check
  - https://github.com/chatterzhao/freely/issues/5352
- promoted_issue_id: I-20261210T135411Z-A
- promoted_issue_path: docs/B2-docs/platform/pr-gate-intake-unreachable/raw-20261210T135411Z/issues/I-20261210T135411Z-A.md
- milestone: M-20261210T135411Z-A
- session_refs: []
