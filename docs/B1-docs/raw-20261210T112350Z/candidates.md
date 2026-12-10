# Candidates

## C-20261210T112350Z-A: raw-issue-pull 顶层 help 与实现参数集对齐

- candidate_format_version: v2
- title: 修正 freely 顶层 usage 中 raw-issue-pull 的 `--project` 幽灵参数
- status: promoted
- decision_reason: 顶层 usage（`freely:1106`）声明 `--project`，实现 `sync/raw-issue-pull` 不接受该 flag，按 help 操作立即 `Unknown: --project`；实现设计（必须在工位内执行）正确，错误在 help 文本。
- next_action: 修改 `docs/system/workspace/scripts/runtime/freely` usage 行 + 新增 help-parity 测试 → pr-create → pr-review → pr-merge
- revisit_trigger: N/A（已 promote）
- design_verdict: bug（帮助契约漂移，设计正确实现文本错误）
- anchor_refs:
  - docs/system/workspace/scripts/runtime/freely:1106
  - docs/system/workspace/scripts/sync/raw-issue-pull:7
  - docs/system/workspace/scripts/sync/raw-issue-pull:57
  - https://github.com/chatterzhao/freely/issues/5303
  - https://gitee.com/zhaoquan/freely/issues/IL1YIE
- acceptance_criteria:
  - 顶层 usage 的 raw-issue-pull 行不再包含 `--project`
  - 顶层 usage 的 raw-issue-pull 行声明 `--raw-key/--target/--platform`，与实现 usage() 一致
  - 新增测试在基线（未修）报 FAIL、修复后 PASS
  - `freely raw-issue-pull --raw-key X --project Y` 仍按设计拒绝（无 --project 实现），但不再被 help 误导
  - 不改变 cmd_raw_issue_pull 分派与 protected-branch 守卫
- promotion_gate: B1 判定继续，无覆盖者；实现设计正确，无反向依赖
- open_questions: []
- acceptance_reviews:
  - reviewer: self-b1-audit
  - mode: single-agent
  - summary: 实现 usage 与顶层 usage 交叉比对，确认仅一处文本错误，无需改守卫
  - verdict: pass
- promoted_issue_id: I-20261210T112350Z-A
- promoted_issue_path: docs/B2-docs/command-wrapper/cli-help-contract/raw-20261210T112350Z/issues/I-20261210T112350Z-A.md
- milestone: M-20261210T112350Z-A
- session_refs: []
