# Candidates

## C-20261209T104357Z-A: doing 归属判定与授权释放

- candidate_format_version: v2
- title: release_doing 归属门禁 + session 降级链
- status: promoted
- decision_reason: 无归属校验导致任何调用方可摘掉别人的 doing，产生误抢
- next_action: 实现 session 链/归属判定/授权释放；补单测
- revisit_trigger: N/A
- acceptance_criteria:
  - 本地无记录且未授权 → 阻塞
  - 有记录且 session 相等 → 可释放；不等且可判 → 判别人，需授权
  - 无法判定 → 默认自己
  - handoff 改绑 session 后接收方读到自己
- promotion_gate: B1 判定继续
- open_questions: []
- design_verdict: 实现未完成（release 无校验）
- anchor_refs:
  - docs/system/workspace/scripts/sync/platform-adapter.py
- promoted_issue_id: I-20261209T104357Z-A
- promoted_issue_path: docs/B2-docs/platform/doing-claims/raw-20261209T104357Z/issues/I-20261209T104357Z-A.md
- milestone: M-20261209T104357Z-A
- session_refs: []
