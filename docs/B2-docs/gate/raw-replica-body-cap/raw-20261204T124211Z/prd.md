# PRD — raw-20261204T124211Z

## Goal

让 raw 副本对账比较「现在推送会写出的正文」与「平台正文」，并保证平台派生正文写回本地时不失真，使 `pr-create-guarded` 不再对健康 raw 报 `content_diverged`。

## Scope

- `scripts/lifecycle/raw-reconciliation-gate.py`：`_local_record()` 改用 `issue_create_contract.platform_body()` 生成正文观测。
- `scripts/lifecycle/raw_reconciliation.py`：暴露内联注释提取函数，`_comments()` 复用它。
- `scripts/sync/platform-adapter.py`：`pull_raw_issue()` 写入前把平台派生文本归一为 `\n`。
- 回归测试扩展：`test-raw-issue-pull-parity.py`（物化 + 对账行为）与 `test-raw-reconciliation.py`（纯比较契约）。

## Non-goals

- 不删除或放宽 `BODY_MAX_LINES`（它是「平台保持可读、全文留在本地」的产品决定）。
- 不放宽 `content_diverged` 的判定强度。
- 不批量改写 27 份超上限 raw 或 45 份带翻倍空行特征的历史文档。
- 不改 `raw_metadata_contract.write_issue()`（输入已是 `\n`，往返稳定）。

## Acceptance

见 `verification/pre-tests.md` AT-101 / AT-102 / AT-103 / AT-104 / AT-201 / AT-202 / AT-301。
