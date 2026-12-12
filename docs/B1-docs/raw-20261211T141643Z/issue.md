---
schema_version: '1'
local_id: raw-20261211T141643Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261211T141643Z-A
platform_ids:
  gitee:
    issue_id: IL28KR
    url: https://gitee.com/zhaoquan/freely/issues/IL28KR
    synced_at: ''
  github:
    issue_id: '5478'
    url: https://github.com/chatterzhao/freely/issues/5478
    synced_at: '2026-12-11T17:10:52Z'
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-11T14:16:54Z'
updated_at: '2026-12-12T05:38:07Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children: []
source_candidate: ''
completed_at: '2026-12-12T04:10:00Z'
closeout_note: ''
severity: P1
---

# feat: review 结论没有分岔出口，放弃路径无命令可走

<!-- workflow_kind: feature -->

## 现象
review 结论只有「放行」和「阻塞」两种效果，没有「继续改」与「放弃」的分岔；一旦判定应当放弃，今天没有任何命令能关闭平台 PR、标记 dropped、或安全处置未合并的提交。

## 根因
1. 结论词汇表只有三态且语义重叠：`review_verdict.py:29` `VALID = {"pass","fail","needs_changes"}`，`review-verdict.sh:38-70` 只有字面 `pass` 返回 0。`fail` 与 `needs_changes` 在门禁上完全等价——都是「阻塞」，但二者的后续动作本应不同（改实现 vs 方向被否）。
2. 没有 dropped 出口：结论里没有「放弃」这一态，因此没有任何命令会去做关闭 PR、把 raw/I-* 置 dropped、写 closeout 证据这一串动作。
3. 放弃只能走人工强退：`wt-close:1001-1022` 对 never-merged 分支要求 `--force --discard-unmerged --reason "违规绕过门禁中，理由充分，是：…"`；而且归档只在「等价实现已被他人 PR 合入」场景才被要求（`wt-close:940-964` 的 `refs/archive/raw-<key>/<ts>`），普通放弃直接丢弃未合并提交，不留存档。
4. 没有任何命令关闭平台 PR：`close-pr` 只在 `pr-merge-guarded` 合并后被调用（:611、:1145），放弃路径上没人调用；PR 会一直 open。

## 影响
- 被否决的 PR 长期挂在平台上，scan 与人都无法判断它是「待审」「待改」还是「已放弃」。
- 放弃动作退化成人工 force + 手写理由，未合并工作可能不可恢复，且理由格式由人保证。
- review 的判断结论（尤其 L0 判方向错）没有与之匹配的收口动作，等于只堵不放。

## 期望
1. 结论分岔成两条明确路径：「继续修改并重推」与「放弃并关闭 PR」，两者都必须由命令执行，不靠人工 force。
2. 放弃路径由命令完成：关闭平台 PR（经 adapter，角色感知）、raw/I-* 置 dropped 并写 closeout_note 证据、未合并 tip 归档到 `refs/archive/raw-<key>/<ts>` 后再删分支。
3. 明确分支保留策略：放弃后分支是立即删除、保留一段时间还是仅保留归档 ref，给出可判定规则与清理入口。
4. 合并门禁只接受「继续」路径的终点（pass），放弃路径不得被合并命令静默绕过。

## 边界
- 不改变「只有字面 pass 才允许合并」。
- B1 的 absorbed/dropped 判断仍是人的判断，命令只负责记录与收口，不自动判定放弃。
- 关闭 PR 的适配层能力缺口见 raw-20261211T142104Z（主平台 PR merge/close 未实现）；本 raw 只定义分岔语义与放弃收口路径。

## 证据
- docs/system/workspace/scripts/worktree/review_verdict.py:29（三态词汇表，无 dropped）
- docs/system/workspace/scripts/worktree/review-verdict.sh:38-70（fail 与 needs_changes 同为阻塞）
- docs/system/workspace/scripts/worktree/wt-close:1001-1022（never-merged 只能 --force --discard-unmerged --reason）
- docs/system/workspace/scripts/worktree/wt-close:940-964（归档仅在 foreign-merge 场景要求）
- docs/system/workspace/scripts/worktree/pr-merge-guarded:611、:1145（close-pr 只在合并后调用）

> **Freely 治理**：这是 raw issue `raw-20261211T141643Z`。实现前请用 `wt-create --raw-key 20261211T141643Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
