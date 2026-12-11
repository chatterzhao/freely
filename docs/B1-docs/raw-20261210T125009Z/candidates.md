# Candidates

## C-20261210T125009Z-A: 合并门禁 PR 判定改为平台无关

- candidate_format_version: v2
- title: pr-merge-guarded 通过 platform-adapter 查询 OPEN PR，支持 gitee primary
- status: promoted
- design_verdict: 实现偏差（门禁硬编码 GitHub，未跟随平台角色抽象）
- anchor_refs:
  - docs/system/workspace/scripts/worktree/pr-merge-guarded:915
  - docs/system/workspace/scripts/sync/platform-adapter.py:2639
  - docs/system/workspace/scripts/sync/platform_roles.py:8
- decision_reason: 复用 platform-adapter 多平台 PR 查询真源，保留 gh 回退，不放宽门禁
- next_action: B2 物化 I-20261210T125009Z-A，RED 测试注入 gitee OPEN PR，dev 实现 pr_open_check + 门禁接线，GREEN
- revisit_trigger: 若 adapter 读失败应 fail-closed，不得当作无 PR
- acceptance_criteria:
  - platform-adapter 提供可注入的 `pr_open_check`，primary 优先、head_ref 精确匹配、只认 open
  - pr-merge-guarded 的 PR gate 调用 adapter 的 pr-open-check，gh 仅作回退
  - 仅 gitee OPEN PR 场景下合并 gate 通过；无 OPEN PR 场景仍拦截
  - 新增 unit 测试，RED→GREEN 证据可追溯
- promotion_gate: B1 判定继续；candidate 字段齐全；acceptance review verdict=pass
- open_questions: []
- acceptance_reviews:
  - reviewer: manager-self-review
  - mode: fresh-process
  - summary: 源码直读三处锚点并实测无 GitHub PR 时合并被拦，确认根因是门禁平台硬编码
  - verdict: pass
- promoted_issue_id: I-20261210T125009Z-A
- promoted_issue_path: docs/B2-docs/runtime/pr-merge-gate/raw-20261210T125009Z/issues/I-20261210T125009Z-A.md
- milestone: M-20261210T125009Z-A
- session_refs: []
