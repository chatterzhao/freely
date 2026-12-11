---
schema_version: '1'
local_id: raw-20261210T052725Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261210T052725Z-A
platform_ids:
  gitee:
    issue_id: IL1U0U
    url: https://gitee.com/zhaoquan/freely/issues/IL1U0U
    synced_at: ''
  github:
    issue_id: '5253'
    url: https://github.com/chatterzhao/freely/issues/5253
    synced_at: ''
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-10T05:27:26Z'
updated_at: '2026-12-11T18:09:48+08:00'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: open
promoted_children: []
source_candidate: ''
completed_at: '2026-12-11T10:20:00Z'
closeout_note: ''
severity: P2
---

# fix: wt-close mistakes foreign merge for own post-merge additions

<!-- workflow_kind: fix -->

## 现象

`wt-close` 的 post-merge 守卫（`postmerge_commit_guard.py`）把「同一 raw key 的另一个分支被合并」误判为「本分支已合并后又追加提交」，于是官方引导的 `--force --discard-unmerged --reason "等价实现已由他人 PR#N 合入"` 被拦截；而 patch-id 对并行重复实现天然不可能等价。

本轮实测（raw-20261104T080305Z）：

- 他人 PR#5169 合并 `fix/raw-20261104T080305Z-b1`（merge `59029371e`，second parent `8e326c6b0`）。
- 本地分支 `fix/raw-20261104T080305Z-schema-corpus-scale`（旧 tip `8f2f3542b`）是从更早 develop 派生的并行实现。
- `git merge-base --is-ancestor 8e326c6b0 8f2f3542b` 返回 1：已合并的实现不是本地分支的祖先。
- `git cherry develop 8f2f3542b` 7 条全部为 `+`（NOT-EQUIV）。
- 但 `git rev-list develop --merges --grep raw-20261104T080305Z --count` 为 1，守卫因此判定 `scenario=post_merge_additions`、`allow_discard=false`。

## 根因

1. `postmerge_commit_guard.py:53-55` 的 `has_merge` 只检查「develop 中是否存在 message 含 raw key 的 merge commit」，不区分：
   - 本分支被合并后追加（R33.16 要保护的真实场景）；
   - 同一 raw 的另一个分支被合并（并行重复实现，patch-id 永远不可能等价）。
2. `wt-close:937-968` 对 `post_merge_additions` 只给两条路：全部 patch-id equivalent，或 `--extracted-into`。并行重复实现两条都走不通，operator 只能：
   - 为重复工作伪造一个新 raw（制造噪声），或
   - 手工 rebase 归零后再 `wt-close --force`。ahead=0 后守卫根本不运行，丢弃没有审计记录，也没有机制化备份——等于用未审计手段绕过「零损失」证明。本次只能手工打 bundle 到 `D:\Temp\opencode\wt-backup\retire-duplicates-20261210.bundle`。
3. 与刚合入的 raw-20261209T023737Z（PR#5180，merge `f54765dd2`）直接冲突：`pr_lifecycle.py:224` 明确引导 operator 执行 `wt-close --force --discard-unmerged --reason "等价实现已由他人 PR 合入"`，而同一命令会被 post-merge 守卫拦截。两个已合入能力互相矛盾。

## 影响

- 重复工位无法按官方引导收口，operator 被迫发明未审计的 workaround。
- 诱导两种坏结果：为重复实现再提一个 PR（与已合入实现冲突/重复），或人工 rebase 归零（丢失证据、无备份）。
- 守卫输出把并行分支描述为「was MERGED, but has N appended commit(s)」，事实错误，误导判断。

## 期望 / 方案方向

原则：不放宽「本分支已合并后追加」的保护；只修正归因，并为「被他人实现取代」增加有证据、可恢复的收口路径。

1. 修正 merge 归因：`has_merge` 改为可证明「本分支被合并」——merge commit 的 second parent 是本地分支 tip 的祖先（或等价祖先关系）；foreign merge 单独标记。
2. 新增 `superseded_by_foreign_merge`（或 duplicate）情形。允许 `--discard-unmerged` 需同时满足：
   - raw issue `phase_state` 为 absorbed/completed，`absorbed_into` 非空，平台 issue closed；
   - 被丢弃 tip 写入 `refs/archive/raw-<key>/<timestamp>`（对象可恢复，不占分支）；
   - closeout 输出与 issue.md closeout_note 记录旧 tip、被丢弃 commit 列表、foreign PR/merge SHA；
   - 若认为对方实现有缺陷，仍必须先 `feedback` 新 raw（或 `--extracted-into`），不允许直接丢。
3. 对齐 `pr_lifecycle.py:224` 的引导与 `wt-close` 实际可执行命令，避免「照提示执行必被拦」。
4. 非目标：不允许 free-text reason 直接覆盖 own-merge 追加场景（R33.16 回归）；不改 protected 分支守卫；不自动关闭他人 PR。

## 验收方向

- RED：构造「raw R 由分支 B1 合并，分支 B2 从更早 develop 并行实现」的仓库，守卫当前返回 `post_merge_additions` 并阻止丢弃；期望识别为 foreign-merge duplicate。
- GREEN：B2 在 raw 已 absorbed/closed、archive ref 与审计记录生成后，可按引导收口；B1 场景（本分支已合并后追加）仍要求 equivalent 或 extracted-into。
- GREEN：`pr_lifecycle.py` 的引导命令与实际 `wt-close` 行为一致，不再自相矛盾。

## 参考

- 守卫来源：`raw-20261114T065554Z`（R33.16，PR#4442 + #4641）
- 被违背的引导：`raw-20261209T023737Z`（PR#5180，`pr_lifecycle.py:224`）
- 本轮现场：PR#5169、merge `59029371e`、旧 tip `8f2f3542b`、bundle 备份路径

> **Freely 治理**：这是 raw issue `raw-20261210T052725Z`。实现前请用 `wt-create --raw-key 20261210T052725Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
