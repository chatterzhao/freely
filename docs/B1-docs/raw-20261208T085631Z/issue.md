---
schema_version: '1'
local_id: raw-20261208T085631Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261208T085631Z-A
platform_ids:
  github:
    issue_id: '5026'
    url: https://github.com/chatterzhao/freely/issues/5026
    synced_at: ''
  gitee:
    issue_id: IL1D17
    url: https://gitee.com/zhaoquan/freely/issues/IL1D17
    synced_at: '2026-12-08T10:21:26Z'
primary_platform: github
canonical_issue_path: docs/B2-docs/ibm/doing-label-preserve-reap/raw-20261208T085631Z/issues/I-20261208T085631Z-A.md
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-08T08:56:31Z'
updated_at: '2026-12-08T10:52:14Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261208T085631Z-A
source_candidate: docs/B1-docs/raw-20261208T085631Z/candidates.md#C-20261208T085631Z-A
completed_at: '2026-12-08T10:25:00Z'
closeout_note: ''
severity: P1
---

# fix: doing 标签写入丢失 + 孤儿认领僵死

## 背景

`raw-20261208T080623Z`（doing 标签在 Gitee 被整组替换静默丢失）在 2026-12-08T08:49:42Z 被**提前关闭**：平台 close 评论写着「拆解为以下任务: 1. I-20261208T080623Z-A」，但该 I-* **从未物化**——所有本地/远端分支都搜不到，develop 只有 raw 被关闭的记录，没有任何实现。

核实结果：

| 检查 | 结果 |
|---|---|
| `git ls-tree -r develop \| grep 20261208T080623Z` | 无任何条目 |
| 全部本地/远端分支搜 `20261208T080623Z` | **均无** |
| `bin/issue-sync.d/lib-platform.sh` doing 保护 | **无**（仍是 `--labels` 整组替换） |
| `bin/issue-sync.d/cmd-update.sh` doing 保护 | **无** |

即：raw 被"absorbed"到一个不存在的 I-*，实际 bug 100% 未修。

## 保留的本体缺陷（两个失败面）

### A. 写入误删：Gitee 标签整组替换会丢掉 `doing`
- `issue_create_contract.py:labels_for()` 只产 `kind/phase/severity`，永不含 `doing`。
- `lib-platform.sh:106` `args+=(--labels "$labels")` → `gitee-issue.py:cmd_update()` `PATCH {"labels":[...]}` = Gitee **整组替换**语义。
- 任何 `issue-sync update` / merge 期 `issue-sync batch` 打到 Gitee，正在持有的 `doing` 被抹掉。
- 结果：持有者被"静默降级"，第二个会话看到 empty doing 就成了新 owner → 两人做同一 issue。

### B. 误存僵死：孤儿 `doing` 无人回收（本轮实测）
raw-20261208T080623Z 自身就是样本：GitHub #5018 / Gitee IL1C5J 均带 `doing`，但
- 无本地认领记录 `.freely/doing-claims/20261208T080623Z.json`
- 无本地 raw 文档、无分支、无工位（gitee + github 均无）

`wt-create` 因此判定 `platform_claimed`（holders=gitee,github）**永久 fail-closed**，而实际没有任何会话在工作。
且无法自我恢复：resume 分支要求"本地记录属于当前 session"，无记录时永远走不通。

## 期望

1. **标签写必须 preserve `doing`**：`_gitee_update` / `issue-sync update` / `batch` 写标签前读当前平台 labels，写回 `文档派生 labels ∪ {doing(若已存在)}`，绝不全量替换丢认领标签。
2. **孤儿 doing 可判定可收敛**：平台有 doing，但 `无本地认领记录` 且 `无该 raw 的分支/工位` → 判孤儿；`wt-create` 给出明确"孤儿认领"诊断并允许受控接管（或提供 `freely doing-reap`），而不是永久 fail-closed。
3. **接管/回收写审计**（谁、何时、依据），可追溯。
4. **false-closure 门禁**：`promote-finalize` 声称把 raw absorbed 到某 I-* 时，必须验证该 I-* 真实存在（本地文件或 develop 树内），否则拒绝关闭——本 raw 就是被这条缺口坑的。

## 验收标准

1. 复现：Gitee issue 打 `doing` → `freely issue-sync update <raw>` → `doing` 仍在。
2. 孤儿场景：平台有 doing + 无本地记录 + 无分支/工位 → `wt-create` 不永久卡死（可诊断/可接管），并有审计记录。
3. false-closure：`promote-finalize` 指向不存在的 I-* 时必须失败，不得关闭平台 issue。
4. `bin/test-all --ci` 全绿，证据绑定 HEAD。

> **Freely 治理**：这是 raw issue `raw-20261208T085631Z`。实现前请用 `wt-create --raw-key 20261208T085631Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
