# Candidates

## C-20261210T135849Z-A: pr-create-guarded 统一 flag 与位置参数解析

- candidate_format_version: v2
- title: 让 pr-create-guarded 真正解析 --title/--body/--base，同时保留位置参数回退
- status: promoted
- design_verdict: bug（公开契约正确，实现接口解析偏离）
- anchor_refs:
  - docs/system/workspace/commands.md:120（公开 flag 契约）
  - docs/system/workspace/scripts/worktree/pr-create-guarded:8（脚本自述 flag 契约）
  - docs/system/workspace/scripts/worktree/pr-create-guarded:28-30（位置参数实现，偏离点）
  - docs/system/workspace/scripts/worktree/pr-create-guarded:560（title/body 下游消费者）
  - docs/B1-docs/raw-20261210T135849Z/issue.md（复现与期望）
- decision_reason: 让实现对齐已发布的公开契约，保留位置参数回退以向后兼容；改动集中在单一脚本，RED/GREEN 可精确验证
- next_action: B2 物化 I-20261210T135849Z-A；pre-tests 覆盖「flag 调用不错位 + 位置参数回退 + --base 默认」；dev 实现 case 解析；test-pre-merge 全绿后提 PR
- revisit_trigger: 若发现其他 guarded 命令存在同类帮助/实现不一致，另开 issue 承接，不混入本 raw
- acceptance_criteria:
  - 按帮助传 `--title "T" --body "B" --base "X"` 时，title/body/base 分别解析为 T/B/X，`--body` 不再被当成位置参数
  - 支持 `--title=T` 等号形式
  - 旧位置参数调用（`$1=title $2=body $3=base`）行为不变，向后兼容
  - 不传任何参数时 base 仍默认 develop，title/body 为空（与改前一致）
  - 既有 pr-create-guarded 相关测试与 `freely check-cross-platform` 全部通过
  - 新增 RED 测试在修复前失败、修复后通过
- promotion_gate: B1 判定继续且无覆盖者；candidate 字段齐全；acceptance review verdict=pass
- open_questions: []
- acceptance_reviews:
  - reviewer: manager-self-review
  - mode: fresh-process
  - summary: 逐行比对 commands.md:120、脚本头 :8 与实现 :28-30，确认公开契约与实现偏离；平台广搜仅本 raw 命中该 claim，gitee IL207H 为角色解析维度（正交）
  - verdict: pass
- promoted_issue_id: I-20261210T135849Z-A
- promoted_issue_path: docs/B2-docs/git-worktree/branch-pr/raw-20261210T135849Z/issues/I-20261210T135849Z-A.md
- milestone: M-20261210T135849Z-A
- session_refs: []
