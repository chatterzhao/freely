---
candidate_id: C-20261210T082550Z-A
status: promoted
source_raw: raw-20261210T082550Z
created_at: 2026-12-11
milestone: M-20261210T082550Z-A
---

## C-20261210T082550Z-A: init 复用 tooling sync（抽取补偿行数）

- candidate_format_version: v2
- title: cmd_init 调用 sync_project_tooling_from_source，抽取补偿 runtime 行数
- status: promoted
- design_verdict: 实现未完成（与 brainstorms.md §0 判定一致）
- anchor_refs:
  - docs/system/workspace/scripts/runtime/freely:6273（sync_project_tooling_from_source 定义）
  - docs/system/workspace/scripts/runtime/freely:21876（cmd_sync_tooling 唯一现有调用方）
  - docs/system/workspace/scripts/runtime/freely:21310（cmd_init 定义，从不调用 sync）
  - docs/system/workspace/scripts/runtime/freely:6279（注释「a fresh project needs the runtime tool dirs … doctor always fail-closes」）
  - bin/check-runtime-size（「the file may only get smaller」；.size-budget=27166）
- decision_reason: 能力已实现却未被 init 消费；修复 = 复用同一函数，抽取该函数净减 freely 行数以通过 check-runtime-size，不绕门禁。
- next_action: B2 物化 I-20261210T082550Z-A；pre-tests 覆盖「init 后新项目出现 bin/scripts/agents」「self-host 不重复复制」「抽取后 sync-tooling 行为不变」「check-runtime-size 通过」；dev 实现抽取 + 调用。
- revisit_trigger: 若抽取出错破坏 sync-tooling 路径，或 check-runtime-size 门禁语义变更。
- acceptance_criteria:
  - `freely init --auto`（外部项目，source=SELF_ROOT）后目标项目出现 `bin/`、`docs/system/workspace/scripts/`、`docs/system/workspace/agents/`（含 agent-roles.toml）
  - self-host（source==target）不重复复制 config 与 tooling（沿用 skip 语义）
  - `freely sync-tooling ...` 抽取出后行为不变
  - `bin/check-runtime-size` 通过（freely 净减行），不得抬高 .size-budget
  - 既有 sync-tooling / windows / cross-platform 相关测试通过
- promotion_gate: 抽取后 sync-tooling 路径与 init 路径均 GREEN，check-runtime-size 通过
- open_questions: []
- acceptance_reviews:
  - reviewer: worker-self-review
  - mode: fresh-process
  - summary: 对照 freely:6273/21876/21310 与父 I-20261208T160811Z-A PRD，确认「能力已实现、init 未消费」为实现未完成；平台广搜仅 IL1WIT 命中该 claim，无 live 覆盖者
  - verdict: pass
- promoted_issue_id: I-20261210T082550Z-A
- promoted_issue_path: docs/B2-docs/runtime/init-runtime-sync/raw-20261210T082550Z/issues/I-20261210T082550Z-A.md
- milestone: M-20261210T082550Z-A
- session_refs: []