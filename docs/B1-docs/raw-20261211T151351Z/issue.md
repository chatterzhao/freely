---
schema_version: '1'
local_id: raw-20261211T151351Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261211T151351Z-A
platform_ids:
  gitee:
    issue_id: IL28U1
    url: https://gitee.com/zhaoquan/freely/issues/IL28U1
    synced_at: ''
  github:
    issue_id: '5488'
    url: https://github.com/chatterzhao/freely/issues/5488
    synced_at: '2026-12-11T18:09:18Z'
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-11T15:13:59Z'
updated_at: '2026-12-11T18:09:18Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: open
promoted_children:
- I-20261211T151351Z-A
source_candidate: docs/B1-docs/raw-20261211T151351Z/candidates.md#C-20261211T151351Z-A
completed_at: '2026-12-11T18:10:00Z'
closeout_note: '已物化为 I-20261211T151351Z-A 并完成 fail-closed 子集'
severity: P1
---

# fix: pr-review-guarded 不自检工位环境，缺工位或缺分支时静默降级

<!-- workflow_kind: fix -->

## 现象
在「PR 创建后由他人 review」的前提下，review 可能在没有工位、没有本地分支的设备上执行。`pr-review-guarded` 不会自检环境，也不会自动还原：环境缺失时要么静默降级继续（可能对空 diff 出结论），要么以与真实原因无关的错误中止。

## 根因
1. 工位解析有静默回退：`:189-192` 用 `git worktree list` 找 `refs/heads/$review_branch` 的工位，找不到就 `_wt_path="${_wt_path:-$ROOT_DIR}"`——把当前树/主仓当成目标工位继续。
2. 不校验分支存在、不 fetch、不校验 HEAD：全文没有 `show-ref` / `rev-parse --verify` / `fetch`；`:511-512` 的 `git diff "$base..$review_branch" > "$_diff_file" 2>/dev/null || true` 吞掉错误，分支不存在时 diff 文件为空，prompt 仍照发（`:576`、`:626` 只判断文件是否存在，不判断是否为空）。
3. dev↔test 一致性门禁在无工位时直接跳过：`worktree-common.sh:225-236` 中 `[[ -z "$_test_wt" || ! -d "$_test_wt" ]] && return 0  # no test worktree, skip`，dev 工位缺失同样 `return 0`——新设备上这条门禁等于不存在。
4. raw 对账要求本地文档：`worktree-common.sh:368-380` 以 `--require-local` 调用 `raw-reconciliation-gate.py`，无本地 raw 文档时直接失败，报错指向副本对账而不是「环境没还原」。
5. PR 可以不存在：`:167-172` 用 `gh pr list`（仅 GitHub）取 PR 号，取不到就 `pr_number="local"` 继续；pass 时 review 文档写入 `- pr_number: local` 并照常推送。
6. 入口闸禁检查的是当前树而不是目标工位：`:135-166` 的 cleanliness 检查针对 `$ROOT_DIR`（脚本所在树），与被 review 分支的工位无关。

## 影响
- 换人/换设备 review 时，环境缺失不会触发还原，只会得到误导性错误或降级结论。
- 空 diff 或错位 diff 可能产出 pass，进而让 pr-merge 放行。
- 门禁强度随环境偶然性变化（无工位时 dev↔test 检查消失）。

## 期望
1. review 启动先做环境自检：目标分支是否存在、对应 dev 工位与伴随 test-pre-merge 工位是否存在、工具链是否同步、raw 文档是否物化、PR 是否在权威平台存在。
2. 自检不通过时自动调用环境还原原语（见 raw-20261211T142546Z），还原后重新自检；仍不达标则阻断，不得静默降级。
3. diff 必须非空且对应 PR head；PR 号必须来自适配层（角色感知），取不到即阻断，不得写 `local`。
4. dev↔test 一致性在工位缺失时不得 skip——要么还原后检查，要么阻断。

## 边界
- 不放宽「只有字面 pass 才允许合并」。
- 还原原语的拆分见 raw-20261211T142546Z；本 raw 只要求 review 侧的自检与自愈。
- 结论留痕与标签一致性见 raw-20261211T141535Z、raw-20261211T142349Z。

## 证据
- docs/system/workspace/scripts/worktree/pr-review-guarded:189-192（工位缺失回退到 ROOT_DIR）
- docs/system/workspace/scripts/worktree/pr-review-guarded:511-512、:576、:626（diff 错误被吞，空 diff 仍进 prompt）
- docs/system/workspace/scripts/worktree/pr-review-guarded:135-166（入口闸禁检查当前树而非目标工位）
- docs/system/workspace/scripts/worktree/pr-review-guarded:167-172（PR 取不到即写 local 并继续）
- docs/system/workspace/scripts/worktree/worktree-common.sh:225-236（无工位时 dev↔test 检查 skip）
- docs/system/workspace/scripts/worktree/worktree-common.sh:368-380（--require-local，无本地文档即失败）

> **Freely 治理**：这是 raw issue `raw-20261211T151351Z`。实现前请用 `wt-create --raw-key 20261211T151351Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
