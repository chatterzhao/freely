---
schema_version: '1'
local_id: raw-20261211T141535Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261211T141535Z-A
platform_ids:
  gitee:
    issue_id: IL28KH
    url: https://gitee.com/zhaoquan/freely/issues/IL28KH
    synced_at: ''
  github:
    issue_id: '5477'
    url: https://github.com/chatterzhao/freely/issues/5477
    synced_at: '2026-12-11T17:10:01Z'
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-11T14:15:45Z'
updated_at: '2026-12-12T05:28:03Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children: []
source_candidate: ''
completed_at: '2026-12-11T19:00:00Z'
closeout_note: ''
severity: P1
---

# fix: review 非 pass 结论不留痕，合并门禁分不清「没审」和「审了不通过」

<!-- workflow_kind: fix -->

## 现象
`freely pr-review-guarded` 只有在 verdict=pass 时才写 review 文档；`fail` / `needs_changes` / `manual_required` 三条路径都不留任何可机读记录，只在终端打印后 exit 1。合并门禁因此无法区分「没审过」和「审过但不通过」。

## 根因
1. `pr-review-guarded:693-731`：review 文档（`cat > "$review_file"`）写在 `if [[ "$_review_verdict" == "pass" ]]` 分支内；`:810-856` 的 `manual_required` / FAILED 分支只打印反馈并 `exit 1`，不写文档、不提交、不推远端。
2. 轮次与会话状态只在本地：`REVIEW_STATE_DIR="$ROOT_DIR/.freely/run"`（:29-31），`review-session.env` 记录 ROUND/SESSION_ID/LAST_VERDICT（:686-690），换设备/换人即丢失；`MAX_ROUNDS=3`（:32）超出后要求 Manager 裁定（:541-560），裁定结论同样只存在于终端。
3. review 对平台零写入：取 PR 号用裸 `gh pr list`（:167-168，绕过 adapter 且仅 GitHub），推送 review commit 用裸 `git push` 且失败只提示 non-fatal（:769-770）；没有 PR 评论、没有标签、没有平台侧 review 状态。
4. 合并侧只能看到「有或没有 pass 文档」：`pr-merge-guarded:952-966` 找不到 `pr-review-raw-<key>.md` 就报 `PR review missing. Run pr-review-guarded first.`——审过但结论是 needs_changes 时，合并者看到的是同一句话。

## 影响
- 跨设备/跨人接手 PR 时，review 结论、轮次、required_fixes 全部不可见，只能靠人转述终端输出。
- 「没审」与「审了不通过」在门禁上同形，Manager 无法据此分岔（继续改 vs 放弃）。
- 重复 review 会重置本地轮次，MAX_ROUNDS 兜底形同虚设。

## 期望
1. 任何结论（pass / needs_changes / 放弃 / manual_required）都必须产出可机读记录，并同时落到分支与平台（PR 评论或标签，经 platform-adapter，角色感知）。
2. 合并门禁能区分 missing / pass / needs_changes / dropped 四态，而不是只有「找不到 pass 文档」。
3. 轮次与结论绑定 PR head sha，换设备可续；平台不可读时记为 debt，不得当作「没审过」。
4. review 侧的平台读写统一走 adapter（不得裸 `gh pr list` / 裸 `git push`）。

## 边界
- 不放宽「只有字面 pass 才允许合并」的规则（#4150/#4154）。
- verdict 解析仍只有 `review_verdict.py` 一个真源；本 raw 不新增第二套解析器。
- 结论与 develop 漂移的新鲜度绑定见 raw-20261211T104942Z；本 raw 只解决「结论留痕与四态可见」。

## 证据
- docs/system/workspace/scripts/worktree/pr-review-guarded:693-731（review 文档只在 pass 分支写）
- docs/system/workspace/scripts/worktree/pr-review-guarded:810-856（manual_required / FAILED 只打印 + exit 1）
- docs/system/workspace/scripts/worktree/pr-review-guarded:29-32、:524-560、:686-690（轮次/会话仅本地）
- docs/system/workspace/scripts/worktree/pr-review-guarded:167-168、:769-770（裸 gh / 裸 push，平台零写入）
- docs/system/workspace/scripts/worktree/pr-merge-guarded:952-981（missing 与 not-pass 在门禁上不可区分）

> **Freely 治理**：这是 raw issue `raw-20261211T141535Z`。实现前请用 `wt-create --raw-key 20261211T141535Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
