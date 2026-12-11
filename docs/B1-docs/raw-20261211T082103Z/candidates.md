# Candidates

## C-20261211T082103Z-A: 无本地 dev/test 工位时 pr-merge 必须 fail-closed

- candidate_format_version: v2
- title: pr-merge 工位缺失路径静默跳过门禁
- status: promoted
- decision_reason: 源/测试工位缺失是换设备、接手 PR、工位清理与未来 merge lane 的真实场景；当前静默跳过使 develop 在零测试证据下被推进，违背 fail-closed 设计。统一前置断言一处覆盖全部漏洞，且不需要 bypass 通道。
- next_action: B2 物化 I-* → RED 测试 → dev 加前置断言 → GREEN → PR 生命周期
- revisit_trigger: 若专职 merge lane 的显式接手命令落地并能重建工位+重跑证据，可重审是否需要放宽；当前无此能力。
- acceptance_criteria:
  - source 分支含 raw-key 时，dev 工位或 test-pre-merge 工位任一缺失 → pr-merge 退出非 0，不推进 develop
  - 错误信息含可执行恢复动作（重建工位 / 重跑 test-gate），并说明跳过原因
  - 两个工位都存在时，原有门禁与 receipt 行为不变（回归）
  - 非 raw 命名分支不受新断言影响（避免误伤）
- promotion_gate: B1 判定继续；无覆盖者；不引入 bypass。
- open_questions: []
- design_verdict: bug（门禁在无工位路径上静默失效）
- anchor_refs:
  - docs/system/workspace/scripts/worktree/pr-merge-guarded:646-653
  - docs/system/workspace/scripts/worktree/pr-merge-guarded:730
  - docs/system/workspace/scripts/worktree/pr-merge-guarded:806-824
  - docs/system/workspace/scripts/worktree/pr-merge-guarded:1005-1019
  - docs/system/workspace/scripts/tests/test-pr-merge-evidence-fail-closed.py
- promoted_issue_id: I-20261211T082103Z-A
- promoted_issue_path: docs/B2-docs/governance/pr-merge-gate/raw-20261211T082103Z/issues/I-20261211T082103Z-A.md
- milestone: M-20261211T082103Z-A
- session_refs: []
