# Candidates

## C-20261211T055438Z-A: wt-adopt-pr 以 PR 为真源原名拉取并从 pr-review 接续

- candidate_format_version: v2
- title: 修复 wt-adopt-pr 的身份与接续语义
- status: promoted
- decision_reason: 现有实现新建 `*-adopt` 分支 + reset，必然产生第二个 PR，且要求重跑 pr-create（新设备无法复现证据）。
- next_action: platform-adapter 增加 fetch-pr/find-prs-by-raw/remote-name；重写 wt-adopt-pr；行为契约测试；契约 audited。
- revisit_trigger: N/A
- acceptance_criteria:
  - 本地分支名 == PR head ref，不产生第二个 PR。
  - fork PR 从 head repo 拉取；own PR 从 adapter 解析的 remote 拉取。
  - 未推送分叉 fail-closed；同机已有工位走 resume。
  - claim 转移有平台 + 本地 + 审计记录。
  - 接续从 pr-review-guarded 开始，不重跑 pr-create。
  - 契约测试断言行为而非源码字符串。
- promotion_gate: 行为测试 RED→GREEN 通过且契约 audited
- open_questions: []
- promoted_issue_id: I-20261211T055438Z-A
- promoted_issue_path: docs/B2-docs/platform/pr-adoption/raw-20261211T055438Z/issues/I-20261211T055438Z-A.md
- milestone: M-20261211T055438Z-A
- session_refs: []
