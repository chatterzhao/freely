---
candidate_id: C-20261206T064906Z-A
status: promoted
source_raw: raw-20261206T064906Z
created_at: 2026-12-05
milestone: M-20261206T064906Z-A
---

## C-20261206T064906Z-A: 吸收归属与 content_diverged 处置引导

- candidate_format_version: v2
- title: 吸收必须走 promote-finalize，content_diverged 必须给可执行命令
- status: promoted
- design_verdict: 实现未完成
- anchor_refs:
  - docs/system/workspace/ibm-framework.md:209-214（sync 触发表缺 raw 吸收行）
  - docs/system/workspace/scripts/tests/test-raw-title-normalize.py:191-193（suggested_command 已是既定可测契约）
  - docs/system/workspace/scripts/worktree/pr-create-guarded:105-107（事实类诊断 never auto-repaired）
  - bin/issue-sync.d/cmd-promote-finalize.sh:3,51-63（唯一正确且幂等的吸收入口）
- decision_reason: 机制已存在但未接线到引导与诊断；补 A（诊断字段 + 失败文案）与 B（B1/B2/workflow 归属 + commands/ibm-framework 触发表）即可闭环，不改判定逻辑。
- next_action: 进入 B2 物化 I-20261206T064906Z-A → RED（诊断字段/文档步骤断言全红）→ dev → GREEN → guarded PR。
- revisit_trigger: 若 review 发现需改 `ok/decision` 或需新增合并命令，则退回 B1 重定问题边界。
- acceptance_criteria:
  - `content_diverged`（platform scope 与 local scope）诊断均携带 `suggested_command`，且字段不参与 `ok/decision`；
  - `pr-create-guarded` Step 0b 失败输出含两条可执行命令与「本地 absorbed + 平台 open ⇒ 未走 promote-finalize」特征判据；
  - B1/B2/workflow 三个 SKILL 与 `commands.md` 全链路图出现 `promote-finalize`；
  - `ibm-framework.md` sync 触发表含「raw 吸收」一行；
  - 同一输入下 `raw_reconciliation.reconcile()` 的 `ok` / `decision` 不变。
- promotion_gate: 独立 acceptance review verdict=pass，且上述验收条件已转为 B2 pre-tests。
- open_questions: []
- acceptance_reviews:
  - reviewer: independent-readonly-reviewer
  - mode: subagent
  - summary: 只读核对 B0 广搜/锚点原文/candidate 字段/里程碑绑定，确认 A+B 未触碰 ok/decision、未新增合并命令、未预填 verdict
  - verdict: pass
- promoted_issue_id: I-20261206T064906Z-A
- promoted_issue_path: docs/B2-docs/platform-sync/close-merged/raw-20261206T064906Z/issues/I-20261206T064906Z-A.md
- milestone: M-20261206T064906Z-A
- session_refs:
  - tool: WorkBuddy
  - session_id: unavailable://current-session
  - jsonl_path: unavailable://not-exposed
  - role: b1-executor
