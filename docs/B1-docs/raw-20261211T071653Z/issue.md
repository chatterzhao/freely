---
schema_version: '1'
local_id: raw-20261211T071653Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261211T071653Z-A
platform_ids:
  gitee:
    issue_id: IL24R7
    url: https://gitee.com/zhaoquan/freely/issues/IL24R7
    synced_at: '2026-12-12T16:50:00Z'
  github:
    issue_id: '5385'
    url: https://github.com/chatterzhao/freely/issues/5385
    synced_at: '2026-12-12T16:50:00Z'
primary_platform: gitee
canonical_issue_path: docs/B2-docs/worktree/postmerge-tree-equivalence/raw-20261211T071653Z/issues/I-20261211T071653Z-A.md
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-11T07:16:53Z'
updated_at: '2026-12-12T16:50:00Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: open
promoted_children:
- I-20261211T071653Z-A
source_candidate: ''
completed_at: '2026-12-12T17:00:00Z'
closeout_note: ''
severity: P2
---

# fix: wt-close 对 tree 相同的 merge 提交误判 NOT-EQUIV

来源 gitee IL24R7 / github #5385。

## 复盘结论
- 并行/跨设备合并后，fix 分支只剩把 develop merge 回来的提交，其 tree 与 develop 完全相同（git diff 空）。
- `postmerge_commit_guard.py` 用 `git cherry` patch-id 判定，merge 提交永远 NOT-EQUIV，导致 `--discard-unmerged` 被拒。
- 修复：增加 tree 级等价回退——两端 tree hash 相同时，所有追加提交（含 merge）视为等价，并输出 `target_tree`/`branch_tree` 证据。
- 真实 tree 差异仍阻断丢弃，不放松零损失原则。
