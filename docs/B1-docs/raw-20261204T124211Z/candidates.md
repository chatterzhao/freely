---
candidate_format_version: v2
source_raw: raw-20261204T124211Z
created_at: 2026-12-04
milestone: M-20261204T124211Z-A
---

# Candidates — raw-20261204T124211Z

## C-20261204T124211Z-A: raw 副本对账的 local 观测与平台投影同源

- candidate_format_version: v2
- title: raw 副本对账的 local 观测与平台投影同源
- status: promoted
- design_verdict: 实现未完成
- anchor_refs: `issue_create_contract.py:44`（`BODY_MAX_LINES = 80`）与 `:226`（`lines += body_lines[:max_lines]`）；`raw-reconciliation-gate.py:31`（`_local_record`）；`raw_reconciliation.py:55`（`_comments`）与 `:69`（`_body`）
- decision_reason: 写入走 `platform_body()` 投影、对账走未投影 markdown，基准不同源；任何人类正文超过 80 行的 raw 必然 `content_diverged`，`pr-create-guarded` 永久不可通过。判据必须改成「现在推送会写出的正文 == 平台正文」，而不是放宽 `content_diverged`。
- next_action: `_local_record()` 改用 `platform_body()` 生成正文观测；`raw_reconciliation` 暴露内联注释提取函数并由 gate 显式传 `comments`；补「截断一致 / 真实漂移」双回归测试
- revisit_trigger: `platform_body()` 的 header 结构或 `BODY_MAX_LINES` 语义变更
- acceptance_criteria:
  - 人类正文超过 `BODY_MAX_LINES` 的 raw，本地投影与平台副本判定为一致（`decision=allow`）
  - 平台正文与本地投影存在真实差异时仍然 `content_diverged` + `decision=block`
  - 带 `### comment-*` 内联块的 raw，注释维度仍然非空且与平台评论一致
  - 缺 H1 的本地文档仍然报 `missing_local_title`，不因改投影而退化
  - 回归测试覆盖「截断一致」与「真实漂移」两种情形
- promotion_gate: 上述测试 GREEN，且 `raw-reconciliation-gate.py` 对本 raw（`raw-20261204T124211Z`）不再报 `content_diverged`
- open_questions: []
- acceptance_reviews:
  - reviewer: self-audit
  - mode: plan-subagent
  - summary: 对照 `platform_body` 226 行截断与 `_local_record` 31–55 行原文观测，确认缺口是判据模型漂移而非平台副本过期；已用 `issue-sync update` 排除「副本过期」假设
  - verdict: pass
- promoted_issue_id: I-20261204T124211Z-A
- promoted_issue_path: docs/B2-docs/gate/raw-replica-body-cap/raw-20261204T124211Z/issues/I-20261204T124211Z-A.md
- milestone: M-20261204T124211Z-A
- session_refs: []

## C-20261204T124211Z-B: 平台派生正文的换行保真物化

- candidate_format_version: v2
- title: 平台派生正文的换行保真物化
- status: promoted
- design_verdict: bug
- anchor_refs: `platform-adapter.py:1946`（`write_text`）；`raw_metadata_contract.py:352`（`write_issue`）；`git config core.autocrlf = true`
- decision_reason: 平台 API 正文是纯 CRLF，`pull_raw_issue()` 用 `write_text` 写回时 `\n` 被翻译成 `\r\n`，产生 `\r\r\n`；任何后续 `read_text`/`write_text` 往返都会把它落成真实多余空行。行数翻倍使 80 行上限砍掉真实内容——本 raw 平台正文真实 55 行、本地 109 行，上限只保留 41 条非空内容中的 30 条。只修 C-A 无法让本 raw 通过验收。
- next_action: `pull_raw_issue()` 在写入前把平台派生文本（正文与镜像评论）归一为 `\n`；补 CRLF 输入的物化回归测试
- revisit_trigger: 出现第二个把平台派生文本写入本地文档的写路径
- acceptance_criteria:
  - CRLF 平台正文物化后，本地文档的人类正文行数与平台正文一致（不翻倍）
  - 物化结果不含 `\r\r\n`，且工作树仍保持仓库既有 CRLF 约定
  - 回归测试覆盖 CRLF 与 LF 两种平台输入
  - 已污染文档可通过重新物化或 `issue-sync update` 收敛，不要求批量重写历史文档
- promotion_gate: 上述测试 GREEN，且本 raw 物化后与平台副本对账通过
- open_questions: []
- acceptance_reviews:
  - reviewer: self-audit
  - mode: plan-subagent
  - summary: 复现 `write_text` 产生 96 个 `\r\r\n`、一次往返后变成 197 行；确认 `write_issue` 输入来自 `read_issue`（已是 `\n`）因此不受影响，修复点唯一
  - verdict: pass
- promoted_issue_id: I-20261204T124211Z-B
- promoted_issue_path: docs/B2-docs/gate/raw-replica-body-cap/raw-20261204T124211Z/issues/I-20261204T124211Z-B.md
- milestone: M-20261204T124211Z-A
- session_refs: []
