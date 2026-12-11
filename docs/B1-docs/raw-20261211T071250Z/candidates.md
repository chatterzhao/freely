# Candidates

## C-20261211T071250Z-A: 登记 commands.md 到打包清单

- candidate_format_version: v2
- title: 修复 pr-merge 打包因 commands.md 缺 allowlist 中止
- status: promoted
- design_verdict: bug（清单缺项——运行时引用的 commands.md 未登记）
- anchor_refs:
  - docs/system/workspace/package-allowlist.txt（维护责任说明）
  - pr-merge 实测 `[runtime-file-parity] ... commands.md ... packaging aborted`
- decision_reason: commands.md 是运行时消费的公开契约，按清单规则必须显式登记；不应削弱 parity 门禁
- next_action: B2 物化 I-20261211T071250Z-A + pre-tests；RED 复现清单缺项，GREEN 验证登记与 parity
- revisit_trigger: N/A
- acceptance_criteria:
  - package-allowlist.txt 显式包含 docs/system/workspace/commands.md
  - runtime-file-parity 检查通过（commands.md 不再被报为 undeclared）
  - 既有 allowlist 条目不被删除或降级
- promotion_gate: B1 判定继续；补 RED/GREEN 证据
- open_questions: []
- promoted_issue_id: I-20261211T071250Z-A
- promoted_issue_path: docs/B2-docs/runtime/package-allowlist-commands/raw-20261211T071250Z/issues/I-20261211T071250Z-A.md
- milestone: M-20261211T071250Z-A
- session_refs: []
