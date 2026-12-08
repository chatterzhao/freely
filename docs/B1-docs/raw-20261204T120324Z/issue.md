---
schema_version: '1'
local_id: raw-20261204T120324Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261204T120324Z-A
platform_ids:
  github:
    issue_id: '4833'
    url: https://github.com/chatterzhao/freely/issues/4833
    synced_at: ''
  gitee:
    issue_id: IL0GU4
    url: https://gitee.com/zhaoquan/freely/issues/IL0GU4
    synced_at: ''
primary_platform: github
canonical_issue_path: docs/B2-docs/gate/cross-raw-governance/raw-20261204T120324Z/issues/I-20261204T120324Z-A.md
last_synced_comment_at:
  github: '2026-12-08T04:23:20Z'
  gitee: '2026-12-08T04:23:20Z'
hash: ''
created_at: '2026-12-04T12:03:26Z'
updated_at: '2026-12-08T04:23:32Z'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: closed
promoted_children:
- I-20261204T120324Z-A
source_candidate: docs/B1-docs/raw-20261204T120324Z/candidates.md#C-20261204T120324Z-A
completed_at: '2026-12-08T04:23:16Z'
closeout_note: ''
severity: P1
---

# fix: GATE 1b 禁止跨 raw 治理修复，105048Z 问题 2 的实物修正无法在同 lane 交付

workflow_kind: fix

## fix: GATE 1b 禁止跨 raw 治理修复，105048Z 问题 2 的实物修正无法在同 lane 交付

| Field | Value |
|-------|-------|
| local_id | `raw-20261204T120324Z` |
| kind | `raw` |
| phase_state | `proposed` |
| canonical | `none` |
| created | 2026-12-04T12:03:26Z |
| updated | 2026-12-04T12:03:26Z |

---

> **Freely 治理**：这是 raw issue `raw-20261204T120324Z`。实现前请用 `wt-create --raw-key 20261204T120324Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

## 现象

`raw-20261204T105048Z`（#4830 / IL0GG5）的问题 2 要求「修正 `raw-20261201T093053Z` 的元数据与 milestone 语义」。但在本 lane（分支 `fix/raw-20261204T105048Z-selfhost-closeout-meta`）中，只要 diff 触及 093053Z 的 issue 文档，`governance-merge-gate` 就以 GATE 1b 拦截：

```
GATE 1: timestamp mismatch in docs/B1-docs/raw-20261201T093053Z/issue.md
branch key: raw-20261204T105048Z (20261204T1050)
issue raw-20261201T093053Z (20261201T0930)
```

## 根因

`governance-merge-gate` 的 GATE 1b（timestamp consistency，约 1290–1361 行）对**所有被本次 merge 触及的 issue 文档**要求时间戳与分支 key 一致，唯一豁免是 `legacy_frontmatter_damaged(baseline_text(...))`（基线 frontmatter 已损坏的结构性修复）。

本 lane 的 diff 同时包含实现路径（`meta_scaffold.py`、`raw_metadata_contract.py`、`governance-merge-gate`、`pretests-gate`、`wt-close`、`orphan_prune.py` 及测试），而 GATE 1b 给出的第 4 条出路——governance-only lane + `FREELY_SKIP_IBM_GATE`——明确写着「`bin/` 与 `docs/system/workspace/scripts/` 等实现路径永远拒绝」。因此：

- 保留 093053Z 文档改动 → GATE 1b 拦截，且无法用合规豁免绕过；
- 移除 093053Z 文档改动 → 问题 2 的**能力**可交付，但**实物修正**无处落地。

矛盾点在于：本 lane 自己的 gate 改动（`_branch_raw_key()`）已经明确写下「A governance repair may legitimately touch a historical dropped raw while the branch ships code for a different raw」——即**新逻辑认为跨 raw 的 dropped 治理修复是合法的**，但更早的 GATE 1b 仍无条件禁止。两者对同一场景给出相反结论。

## 影响

1. 「能力」与「应用」被迫分离：105048Z 只能交付 superseded 收口的契约/门禁/测试，093053Z 的 raw / I-* / milestone 仍停留在 `absorbed` + `completed_issues` 的矛盾状态（「没有落地的完成」）。
2. 该矛盾状态会持续误导后续审计与 milestone 统计。
3. 缺少受支持的跨 raw 治理修复通道，实践中只能靠「再开一条 lane」绕过，而这条 lane 又需要为已关闭的 raw 重新开分支，治理语义含糊。

## 修复方案

1. 为 GATE 1b 增加受支持的「跨 raw 治理修复」判定：当被触及的 issue 属于**历史终态 raw**（`dropped`/`absorbed` 且 `platform_state: closed`），且本次 diff 的实现路径**不涉及该 raw 的能力 owner**（即改动集中在治理文档 + 与该 raw 无关的实现），允许放行，并在输出中以 warning 记录「跨 raw 治理修复」及理由。
2. 显式禁止滥用：跨 raw 修复不得改变目标 raw 的 `promoted_children` 之外的语义，不得新增 I-*，不得把目标 raw 从终态改回活跃态。
3. 补一条回归测试：分支 key 与被触及 issue 时间戳不一致、但目标为历史终态 raw 时，gate 放行并给出 warning；目标为活跃 raw 时仍然拦截。
4. 在上述通道落地后（或作为过渡），用独立 lane 把 superseded 收口应用到 `raw-20261201T093053Z`：
   - `docs/B1-docs/raw-20261201T093053Z/issue.md` → `phase_state: dropped`、`absorbed_into`/`canonical_issue_path` 清空、`closeout_note` 指向 `raw-20261201T130058Z`；
   - `docs/B2-docs/platform/adapter-rest-fallback/raw-20261201T093053Z/issues/I-20261201T093053Z-A.md` → `phase_state: dropped` + `closeout_note`；
   - `docs/milestones.md` 的 `M-20261201T093053Z-A` → 从 `completed_issues` 移入 `dropped_issues`。

## 复现

```bash
# 在 105048Z lane 中修改 093053Z 文档后：
PYTHONUTF8=1 bash bin/governance-merge-gate --staged \
  --target-branch develop \
  --source-branch fix/raw-20261204T105048Z-selfhost-closeout-meta
# → GATE 1: timestamp mismatch in docs/B1-docs/raw-20261201T093053Z/issue.md
```

### comment-20261208T042318Z
- source: system
- event: promote_finalized
- children: ["I-20261204T120324Z-A"]

拆解为以下任务:
1. [I-20261204T120324Z-A](will-be-updated)
