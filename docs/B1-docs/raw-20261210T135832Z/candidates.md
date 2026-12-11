# Candidates

## C-20261210T135832Z-A: --json 模式抑制 dev banner，保证机器可解析

- candidate_format_version: v2
- title: wrapper banner 污染 --json 机器消费输出
- status: promoted
- decision_reason: dogfood harness 合并 stderr→stdout 时，wrapper 无条件 dev banner 导致 json.load 失败；按 --json 条件抑制可一处覆盖所有命令，保留人类提示。
- next_action: B2 物化 I-* → RED 子进程测试 → dev 修复 bin/freely → GREEN → PR 生命周期
- revisit_trigger: 若设计正式要求 dev banner 必须在 --json 模式仍出现在 stderr，需重审本 candidate。
- acceptance_criteria:
  - `--json` 模式 stdout 可被 json.load 解析（harness-status 命令）
  - `--json` 模式 stderr 不含 `  ▸ freely [dev]` banner
  - 非 `--json` 命令仍打印 dev banner（回归保护）
- promotion_gate: B1 判定继续；无覆盖者；不删除 dev banner 全局能力。
- open_questions: []
- design_verdict: bug（机器消费场景下 wrapper 输出流隔离不足）
- anchor_refs:
  - docs/system/workspace/scripts/runtime/harness_status.py:344
  - bin/freely:38-40
  - docs/B2-docs/command/feedback-edit/raw-20261210T100818Z/verification/pre-tests.md
- promoted_issue_id: I-20261210T135832Z-A
- promoted_issue_path: docs/B2-docs/cli/harness-status/raw-20261210T135832Z/issues/I-20261210T135832Z-A.md
- milestone: M-20261210T135832Z-A
- session_refs: []
