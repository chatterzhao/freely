---
candidate_id: C-20261129T085408Z-A
status: promoted
source_raw: raw-20261129T085408Z
created_at: 2026-12-07
milestone: M-20261129T085408Z-A
---

## C-20261129T085408Z-A: 在 freely CLI dispatch 暴露 test-lane 与 check-epics-map

- candidate_format_version: v2
- title: dispatch 透传 test-lane / check-epics-map 到既有 bin 脚本，并加聚焦回归测试
- status: promoted
- design_verdict: 实现未完成
- anchor_refs: freely-dev-loop-execution/SKILL.md:49-51；freely-doc-B2_IBM-execution/SKILL.md:317；runtime/freely:27126 dispatch 模式；bin/test-lane、bin/check-epics-map
- decision_reason: 两个实现都在 bin，仅缺 dispatch 接线；最小改动消除文档承诺与 CLI 暴露漂移。
- next_action: B2 物化 I-20261129T085408Z-A：dispatch 增 test-lane/check-epics-map exec case + usage 行；新增 test-test-lane-check-epics-map-dispatch.py；RED→dev→GREEN。
- revisit_trigger: 若要升级 command_name_contract 强制 dispatch，另开 issue。
- acceptance_criteria:
  - `freely test-lane`、`freely check-epics-map` 从仓库根与其他 cwd 用 --project 可调用。
  - bin 脚本行为与 freely fleet-status 不变。
  - 聚焦回归测试断言 dispatch 暴露与端到端可调用。
- promotion_gate: dispatch 改动 + 回归测试通过，且不改相邻命令语义。
- open_questions: []
- acceptance_reviews:
  - reviewer: self-dogfood-reviewer
    mode: plan-subagent
    summary: 复核三份文档分层与锚点，确认实现未完成、Option A 最小。
    verdict: pass
- promoted_issue_id: I-20261129T085408Z-A
- promoted_issue_path: docs/B2-docs/command-wrapper/test-lane-check-epics-map-dispatch/raw-20261129T085408Z/issues/I-20261129T085408Z-A.md
- milestone: M-20261129T085408Z-A
- session_refs: []
