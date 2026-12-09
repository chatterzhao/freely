---
candidate_id: C-20261208T145938Z-A
status: promoted
source_raw: raw-20261208T145938Z
created_at: 2026-12-08
milestone: M-20261208T145938Z-A
---

## C-20261208T145938Z-A: develop 同步幂等与冲突标记 fail-closed
- candidate_format_version: v2
- title: 修 pr-create Step 1b 假脏、hook 冲突标记检测、pr-merge 重复 merge 保护
- status: promoted
- design_verdict: 实现不完整 + bug（与 brainstorms.md §0 一致）
- anchor_refs: pr-merge-guarded:800-804「update-ref moves only the ref… fake dirty files」；wt-create:1066-1068「fake reverse staged diff」；LAWS.md「结果全 CLEAN」；hooks/ 目录 grep 冲突标记零命中
- decision_reason: 同一风险在 pr-merge/wt-create 已修但 pr-create 未修；残留冲突标记检测完全缺失；这三个缺口共同造成重复 merge + 事后 cleanup。
- next_action: B2 物化 I-20261208T145938Z-A → RED → dev → GREEN → PR → merge → wt-close。
- revisit_trigger: 若 pr-create Step 1b 已有人修复，或重复 merge 根因另 lane 收敛，重新审视 scope。
- non_goals: 删除历史 merge commit；放宽 develop 保护；改 pr-create Step 3 `--no-rebase` 语义；改多命令判据模型（Option B）。
- acceptance_criteria:
  - AC-1: pr-create Step 1b 在 base 为当前分支时，要求工作区 clean 并走 `git merge --ff-only`，非当前分支才 `git update-ref`；fetch 失败/分叉保持 warning，不 fail-open。
  - AC-2: pre-commit 与 reference-transaction hook 对提交/进入 develop 的内容做残留冲突标记检测，命中即 fail-closed（非 WARN）。
  - AC-3: pr-merge-guarded 对同一 raw key 已合并进 develop 的分支拒绝二次 merge（幂等退出，不产生新 merge commit）。
  - AC-4: 补 RED/GREEN 回归测试覆盖 AC-1~AC-3，且不回归既有 develop 保护断言。
- promotion_gate: B1 §0 二元决策=继续；锚点逐字可命中；promoted_issue_id 确定；无 open_questions 阻塞。
- open_questions: []
- acceptance_reviews:
  - round: 1
    reviewer: self-review
    mode: inline
    verdict: pass
    summary: 复用既有 ff-only 模式但保留 pr-create 的 warning 语义；C 的三项检测均 fail-closed；Option B 影响面过大显式排除。
- promoted_issue_id: I-20261208T145938Z-A
- promoted_issue_path: docs/B2-docs/worktree/develop-ref-sync/raw-20261208T145938Z/issues/I-20261208T145938Z-A.md
- milestone: M-20261208T145938Z-A
- session_refs:
  - tool: codebuddy
  - session_id: current
  - jsonl_path: unavailable://session-api
  - role: worker
