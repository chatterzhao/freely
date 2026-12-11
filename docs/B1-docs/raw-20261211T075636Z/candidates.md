# Candidates

## C-20261211T075636Z-A: clean 态修复纯快进式平台漂移

- candidate_format_version: v2
- title: develop-push attempt 在 clean 态收敛双平台 develop
- status: promoted
- design_verdict: bug（能力缺口——clean 态跳过平台一致性修复）
- anchor_refs:
  - docs/system/workspace/scripts/runtime/freely（cmd_develop_push clean 分支）
  - docs/system/workspace/scripts/worktree/wt-create:1069-1074（分叉硬拦截）
- decision_reason: pr-merge 只推 primary 平台时，intake 平台落后属纯快进漂移，应在受控入口自动收敛
- next_action: B2 物化 I-20261211T075636Z-A + RED/GREEN functional 测试
- revisit_trigger: N/A
- acceptance_criteria:
  - clean 态下两平台 develop 互为祖先且不等时，attempt 输出 platform_sync 并收敛
  - 真分叉（非祖先）时不动，保留原拒绝语义
  - 既有 pending followthrough 推送行为不变
- promotion_gate: B1 判定继续；functional RED/GREEN 证据
- open_questions: []
- promoted_issue_id: I-20261211T075636Z-A
- promoted_issue_path: docs/B2-docs/runtime/develop-push-platform-sync/raw-20261211T075636Z/issues/I-20261211T075636Z-A.md
- milestone: M-20261211T075636Z-A
- session_refs: []
