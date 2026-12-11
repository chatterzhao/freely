# Candidates

## C-20261210T082712Z-A: init 移除不存在的 --ai 参数（提示 + 内部自调用）

- candidate_format_version: v2
- title: fix — init 不再传递不存在的 --ai 参数（自伤路径）
- status: promoted
- decision_reason: `cmd_init` 参数解析器没有 `--ai`，但 init 提示框、重置提示框、缺参提示与 `ensure_runtime_workcell_initialized_for_launch` 内部自调用仍在传递/宣传它，形成必然 `unknown arg: --ai` 的自伤路径。属实现偏离自身 CLI 契约的 bug。
- next_action: B2 物化 I-* → RED 测试 → dev 修复 → GREEN → PR 生命周期
- revisit_trigger: 若 CLI 后续正式引入 `--ai` 参数并统一工具选择机制，需重审本候选。
- acceptance_criteria:
  - init 提示框与重置提示框不再出现 `--ai`，改用 `--tool-adapter <name>`
  - 项目未初始化缺参提示改用 `--tool-adapter <name>`
  - `ensure_runtime_workcell_initialized_for_launch` 内部自调用不再传 `--ai`
  - RED→GREEN 测试证明（test-init-ai-param-01.py）
- promotion_gate: B1 判定继续；raw 复盘已确认 --ai 零解析、自调用必死；无覆盖者。
- open_questions: []
- design_verdict: bug（CLI 契约自伤 + 误导性提示）
- anchor_refs:
  - docs/system/workspace/scripts/runtime/freely:2592（缺参提示）
  - docs/system/workspace/scripts/runtime/freely:13381（内部自调用）
  - docs/system/workspace/scripts/runtime/freely:21420（init 提示框）
- promoted_issue_id: I-20261210T082712Z-A
- promoted_issue_path: docs/B2-docs/cli/init-ai-param/raw-20261210T082712Z/issues/I-20261210T082712Z-A.md
- milestone: M-20261210T082712Z-A
- session_refs: []
