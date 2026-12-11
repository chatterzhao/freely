# Candidates

## C-20261211T080613Z-A: rev-parse 结果去 CR

- candidate_format_version: v2
- title: 修复平台漂移收敛被 rev-parse 尾部 CR 击穿
- status: promoted
- design_verdict: bug（环境适配缺口）
- anchor_refs:
  - docs/system/workspace/scripts/runtime/freely（cmd_develop_push clean 态）
  - 实测 od -c 显示 rev-parse 输出尾部 
- decision_reason: SHA 必须先清洗再做祖先判定与推送，否则真分叉误判使修复失效
- next_action: B2 物化 I-20261211T080613Z-A + CR mock RED/GREEN
- revisit_trigger: N/A
- acceptance_criteria:
  - rev-parse 带 CR 时 clean 态仍能输出 platform_sync 并收敛两平台
  - 不带 CR 的既有 functional 测试仍通过
- promotion_gate: B1 判定继续
- open_questions: []
- promoted_issue_id: I-20261211T080613Z-A
- promoted_issue_path: docs/B2-docs/runtime/develop-push-rev-parse-cr/raw-20261211T080613Z/issues/I-20261211T080613Z-A.md
- milestone: M-20261211T080613Z-A
- session_refs: []
