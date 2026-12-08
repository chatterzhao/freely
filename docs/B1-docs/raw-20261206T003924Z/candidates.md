---
candidate_id: C-20261206T003924Z-A
status: promoted
source_raw: raw-20261206T003924Z
created_at: 2026-12-06
milestone: M-20261206T003924Z-A
---

## C-20261206T003924Z-A: wt-create doing 认领失败静默退出修复

- candidate_format_version: v2
- title: 让 wt-create 的 doing 认领 rc=3 / rc=1 分支可达并给出恢复命令
- status: promoted
- design_verdict: bug
- anchor_refs: >-
  platform-adapter.py CLI L2266–2269（0=acquired/3=claimed/1=degraded）；
  wt-create L414–419 注释（读失败是债、不阻塞）；
  raw-20261205T084654Z §4（不改 resume/认领只加全新创建路径）；
  issue 评论 2026-12-06T01:21:18Z（最小复现 + `|| _claim_rc=$?` 修复建议）
- decision_reason: >-
  `set -e` 吞掉命令替换 rc，导致 rc=3 与 rc=1 两个分支都不可达；
  只做最小 rc 捕获修复，并把“中断恢复”落为可操作恢复命令，不引入设备归属新协议。
- next_action: B2 物化 I-20261206T003924Z-A → RED → 修复 wt-create → GREEN → PR
- revisit_trigger: 若后续确实需要区分“自己的 doing 残留”与“他人占位”，另开 raw 引入归属协议
- acceptance_criteria:
  - claim-doing rc=3 时 wt-create 打印“已被其他会话/设备认领”提示块与 release-doing/wt-close 恢复命令，不静默退出
  - claim-doing rc=1 时 wt-create 打印 degraded/sync-debt 提示并继续，不静默中止
  - 新增 shell 级回归，模拟 rc=3 / rc=1，断言提示块、退出码稳定、未继续建工位
  - 不绕过 doing 认领门禁；resume 路径不重复认领
- promotion_gate: B2 pre-tests 全量齐备；新增 shell 回归在 develop 基线 RED
- open_questions:
  - doing label 无归属，无法严格识别 self/other；本 issue 以提示 + 恢复命令兜底
- acceptance_reviews:
  - reviewer: issue-comment-owner
  - mode: issue-comment
  - summary: 复现并验证修复建议；指出 rc=1 同样受影响、测试缺口在 shell rc 传播；确认 self/other 识别需另立协议
  - verdict: pass
- promoted_issue_id: I-20261206T003924Z-A
- promoted_issue_path: docs/B2-docs/git-worktree/wt-create/raw-20261206T003924Z/issues/I-20261206T003924Z-A.md
- milestone: M-20261206T003924Z-A
- session_refs: []
