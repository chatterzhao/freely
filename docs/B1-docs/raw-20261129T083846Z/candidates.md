---
candidate_id: C-20261129T083846Z-A
status: promoted
source_raw: raw-20261129T083846Z
created_at: 2026-12-06
milestone: M-20261129T083846Z-A
---

## C-20261129T083846Z-A: 在 freely CLI dispatch 暴露 wt-fleet-status

- candidate_format_version: v2
- title: 让 `freely wt-fleet-status` 经 dispatch 透传到 bin/wt-fleet-status，并加聚焦回归测试
- status: promoted
- design_verdict: 实现未完成
- anchor_refs: AGENTS.md:106（入口承诺）；runtime/freely:27126（fleet-status dispatch 模式）；runtime/freely harness-status/projections exec 透传；bin/wt-fleet-status（既有实现）
- decision_reason: 文档与 skill 承诺 `freely wt-fleet-status`，实现已在 bin 层，仅缺 dispatch 接线；最小改动即可消除漂移，且不改 fleet-status。
- next_action: B2 物化 I-20261129T083846Z-A：runtime dispatch 增 `wt-fleet-status) exec "$SELF_ROOT/bin/wt-fleet-status" "$@" ;;` + usage；新增 test-wt-fleet-status-dispatch.py；RED→dev→GREEN。
- revisit_trigger: 若后续要把「必须 dispatch case」升级为 command_name_contract 硬检查，另开 issue。
- acceptance_criteria:
  - `freely wt-fleet-status --project <root>` 从仓库根和其他 cwd 均可运行，exit 0 且输出 WORKTREE 表。
  - `freely fleet-status` 行为不变。
  - 聚焦回归测试断言 dispatch 暴露与端到端可调用，RED 为红、修复后绿。
- promotion_gate: dispatch 改动 + 回归测试通过，且不改 fleet-status 语义。
- open_questions: []
- acceptance_reviews:
  - reviewer: self-dogfood-reviewer
    mode: plan-subagent
    summary: 复核三份文档分层与锚点，确认 design_verdict=实现未完成，Option A 最小且不改相邻命令。
    verdict: pass
- promoted_issue_id: I-20261129T083846Z-A
- promoted_issue_path: docs/B2-docs/command-wrapper/wt-fleet-status-dispatch/raw-20261129T083846Z/issues/I-20261129T083846Z-A.md
- milestone: M-20261129T083846Z-A
- session_refs: []
