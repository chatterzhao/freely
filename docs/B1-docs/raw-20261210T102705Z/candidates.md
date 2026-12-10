---
candidate_id: C-20261210T102705Z-A
status: promoted
source_raw: raw-20261210T102705Z
created_at: 2026-12-10
milestone: M-20261210T102705Z-A
---

## C-20261210T102705Z-A: raw issue 创建后支持重分类 severity/kind

- candidate_format_version: v2
- title: 为 `freely feedback` 增加重分类 severity/kind 的受支持路径
- status: promoted
- design_verdict: 实现未完成（与 brainstorms.md §0 一致）
- anchor_refs:
  - `docs/system/workspace/scripts/sync/platform-adapter.py:3021` `severity_from_replicas`「Two different *explicit* values are a hard conflict… the caller must fail closed」
  - `docs/system/workspace/scripts/runtime/freely:25270-25280` `feedback edit`「At least one of --title or --body must be provided」
- decision_reason: 单一 CLI 命令一步重分类，复用既有 severity fail-closed 语义；CLI First（宪法 §10.1）
- next_action: B2_IBM 物化 `I-20261210T102705Z-A` + PRD + pre-tests + tasks → 实现 `freely feedback relabel` + 回归测试
- revisit_trigger: 若 `platform-adapter.py update-issue` 无法同时写 label + body meta，回此候选重选方案
- acceptance_criteria:
  - `freely feedback relabel --raw-key <key> --severity P1` 将双平台 `severity/P1` 标签与 body meta 快照同步为 P1
  - `freely feedback relabel --raw-key <key> --kind feature` 将 body `<!-- workflow_kind: feature -->` 更新
  - 双平台 label 与 meta 快照不一致时 fail-closed（复用 severity_from_replicas 冲突语义）
  - 新增回归测试：create → relabel → 双平台 label + meta 快照一致
  - `bin/check-runtime-size` 不新增净行（净减或外抽到 `bin/`）
- promotion_gate: brainstorms.md 与 candidates.md 齐备；milestones.md 已添加 M-20261210T102705Z-A；design_verdict 与 §0 判定一致
- open_questions: []
- acceptance_reviews: []
- promoted_issue_id: I-20261210T102705Z-A
- promoted_issue_path: docs/B2-docs/command-wrapper/feedback-relabel/raw-20261210T102705Z/issues/I-20261210T102705Z-A.md
- milestone: M-20261210T102705Z-A
- session_refs: []