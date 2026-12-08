# Implementation Decision Note — raw-20261204T124211Z

- issue_id: I-20261204T124211Z-A
- related_issues: I-20261204T124211Z-B

## Implementation Decision Note

- decision: 让 raw 副本对账的 local 观测走与推送相同的 `platform_body()` 投影，并把平台派生正文的换行在物化写回前归一为 `\n`。
- why_this: 写入用投影、对账用原文是判据模型漂移；平台正文是 CRLF 而 `write_text` 会二次翻译，是物化失真。两者叠加使本 raw（平台正文真实 55 行、本地 109 行）在 80 行上限下只保留 41 条非空内容中的 30 条，`pr-create-guarded` 永久不可通过。
- alternatives_considered: 在 `_local_record()` 里手工施加 `body_lines[:80]`（与 header 行数、`strip_repeated_header`、`drop_comment_channel` 全部耦合，投影一改就再次失配）；删除 `BODY_MAX_LINES`（与 raw 的非目标冲突，且改变 27 份 raw 的平台正文）；在 `discover_raw_replicas()` 边界统一归一（对账侧 `_body()` 已自行归一，收益重复、影响面更大）；给 `write_text` 传 `newline="\n"`（会把工作树从 CRLF 改成 LF，产生全仓换行噪声）。
- boundary_non_goals: 不放宽 `content_diverged`；不删除或放宽 `BODY_MAX_LINES`；不批量重写 27 份超上限 raw 与 45 份带翻倍空行特征的历史文档；不改 `raw_metadata_contract.write_issue()`。
- residual_risk: 已污染的历史文档仍需重新物化或 `issue-sync update` 才能收敛；`BODY_MAX_LINES` 仍是平台正文的节选上限，本轮只保证它不再被当作漂移证据，没有改变平台可读性策略。
- verification: 见 `verification/pre-tests.md` AT-101 / AT-102 / AT-103 / AT-104 / AT-201 / AT-202 / AT-301。
