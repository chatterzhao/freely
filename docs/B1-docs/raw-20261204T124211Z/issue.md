---
schema_version: '1'
local_id: raw-20261204T124211Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261204T124211Z-A
platform_ids:
  github:
    issue_id: '4834'
    url: https://github.com/chatterzhao/freely/issues/4834
    synced_at: ''
  gitee:
    issue_id: IL0H0C
    url: https://gitee.com/zhaoquan/freely/issues/IL0H0C
    synced_at: ''
primary_platform: github
canonical_issue_path: docs/B2-docs/gate/raw-replica-body-cap/raw-20261204T124211Z/issues/I-20261204T124211Z-A.md
last_synced_comment_at:
  github: '2026-12-05T05:55:15Z'
  gitee: '2026-12-05T05:55:15Z'
hash: ''
created_at: '2026-12-04T12:42:12Z'
updated_at: '2026-12-05T05:55:27Z'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: closed
promoted_children:
- I-20261204T124211Z-A
- I-20261204T124211Z-B
source_candidate: ''
completed_at: '2026-12-05T05:55:09Z'
closeout_note: ''
severity: P1
---

# fix: 长正文 raw 永远 content_diverged（投影行数上限不同源）

workflow_kind: fix

## fix: 长正文 raw 永远 content_diverged（投影行数上限不同源）

| Field | Value |
|-------|-------|
| local_id | `raw-20261204T124211Z` |
| kind | `raw` |
| phase_state | `proposed` |
| canonical | `none` |
| created | 2026-12-04T12:42:12Z |
| updated | 2026-12-04T12:42:12Z |

---

> **Freely 治理**：这是 raw issue `raw-20261204T124211Z`。实现前请用 `wt-create --raw-key 20261204T124211Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

workflow_kind: fix

## 背景

`pr-create-guarded` 的 raw replica reconciliation 报 `content_diverged`，
但平台副本与本地文档的**投影**完全一致，差异只来自投影的行数上限。

## 问题

`docs/system/workspace/scripts/sync/issue_create_contract.py:44` 定义
`BODY_MAX_LINES = 80`，`platform_body()` 用 `lines += body_lines[:max_lines]`
截断人类正文。

而 `docs/system/workspace/scripts/lifecycle/raw-reconciliation-gate.py:31`
的 `_local_record()` 直接用 `read_issue()` 的**完整 markdown body** 作为 local
观测，没有走同一个 `platform_body()` 投影。

结果：任何人类正文超过 80 行的 raw，local 观测永远比平台副本长，
`canonical_projection` 必然报 `content_diverged`，`decision=block`，
`pr-create-guarded` 永远无法通过。

## 证据

- 复现：`bash bin/pr-create-guarded`（分支 `fix/raw-20261204T105048Z-selfhost-closeout-meta`）
  → `[raw-reconciliation] local: content_diverged` → `[PR-CREATE] raw replicas are inconsistent`
- 平台侧正确：`gh issue view 4830 --json body` 与本地
  `python3 docs/system/workspace/scripts/sync/issue_create_contract.py body ...`
  输出逐字一致（含 80 行截断），说明写入链路无损，差异只在比较基准。
- 规模：923 份 `docs/B1-docs/raw-*/issue.md` 中有 30 份超过 80 行上限，
  包括 `raw-20260624T013737Z`(508)、`raw-20261204T105048Z`(161)、
  `raw-20260706T232728Z`(126)、`raw-20260507T073000Z`(123) 等。
- 先跑 `freely issue-sync update raw-<key>` 把平台正文刷新到最新投影，
  仍然 `content_diverged`——证明不是「平台副本过期」，而是比较基准不同源。

## 期望

1. local 维度与平台维度使用**同一个** `platform_body()` 投影做比较，
   或显式把 `BODY_MAX_LINES` 截断同时施加到两侧。
2. 增加回归测试：人类正文超过 `BODY_MAX_LINES` 的 raw，
   本地投影与平台副本必须判定为一致。
3. 明确 `BODY_MAX_LINES` 的语义：若它是有意的平台正文上限，
   就不能被当成副本漂移的证据；若它不是有意的，
   应改为无损投影并同步更新调用方。
4. 修好之后，30 份受影响 raw 的历史工位可以重新走 `pr-create-guarded`。

## 非目标

- 不批量改写这 30 份 raw 的正文去迁就 80 行上限。
- 不放宽 replica reconciliation 的判定强度。

## 验收

1. 超过 `BODY_MAX_LINES` 的 raw 不再被报 `content_diverged`。
2. 真实副本漂移（平台正文与本地投影不同）仍然被 block。
3. 回归测试覆盖「截断一致」与「真实漂移」两种情形。

### comment-20261205T055512Z
- source: system
- event: promote_finalized
- children: ["I-20261204T124211Z-A", "I-20261204T124211Z-B"]

拆解为以下任务:
1. [I-20261204T124211Z-A](will-be-updated)
2. [I-20261204T124211Z-B](will-be-updated)
