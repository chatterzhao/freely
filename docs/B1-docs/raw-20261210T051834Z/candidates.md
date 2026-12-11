# Candidates

## C-20261210T051834Z-A: 存量 milestone 队列校准工具

- candidate_format_version: v2
- title: 校准 milestones.md 中 completed 未入 completed_issues 的存量漂移
- status: promoted
- design_verdict: bug（存量数据漂移）
- anchor_refs:
  - docs/milestones.md（三种队列写法）
  - docs/B2-docs/config/acp-tool-config/raw-20261209T080840Z/issues/I-20261209T080840Z-A.md（phase=completed, platform=closed）
- decision_reason: 已有本地完成证据的条目应进 completed_issues；不确定项保留并报告
- next_action: B2 物化 I-20261210T051834Z-A + 幂等 RED/GREEN
- revisit_trigger: 平台 closedAt 接入后复核 1 条 uncertain
- acceptance_criteria:
  - --dry-run 输出按 key 的判决依据与报告
  - --apply 只改有本地完成证据的条目，重复执行零新增改动
  - 已知实例 M-20261209T080840Z-A 被修正
- promotion_gate: B1 判定继续
- open_questions: []
- promoted_issue_id: I-20261210T051834Z-A
- promoted_issue_path: docs/B2-docs/runtime/milestone-calibration/raw-20261210T051834Z/issues/I-20261210T051834Z-A.md
- milestone: M-20261210T051834Z-A
- session_refs: []
