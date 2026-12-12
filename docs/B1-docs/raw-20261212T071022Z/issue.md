---
schema_version: '1'
local_id: raw-20261212T071022Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261212T071022Z-A
platform_ids:
  gitee:
    issue_id: IL2B6C
    url: https://gitee.com/zhaoquan/freely/issues/IL2B6C
    synced_at: '2026-12-12T17:30:00Z'
  github:
    issue_id: '5511'
    url: https://github.com/chatterzhao/freely/issues/5511
    synced_at: '2026-12-12T17:40:00Z'
primary_platform: gitee
canonical_issue_path: docs/B2-docs/worktree/wt-adopt-pr-empty-clone/raw-20261212T071022Z/issues/I-20261212T071022Z-A.md
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-12T07:10:22Z'
updated_at: '2026-12-12T09:23:41Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261212T071022Z-A
source_candidate: ''
completed_at: '2026-12-12T17:40:00Z'
closeout_note: ''
severity: P1
---

# fix: wt-adopt-pr tab 解析在 head_clone_url 为空时字段错位

来源 gitee IL2B6C。

## 复盘结论
- `wt-adopt-pr` 把 9 个 PR 字段用 tab 拼接，bash `read` 会折叠连续 tab；gitee 同仓 PR 的 head_clone_url 为空串，导致 base_ref 左移一位，被误判为非集成分支。
- 修复：Python 侧对空字段输出占位符 `__FREELY_EMPTY__`，bash 侧读取后还原为空串。
- 新增回归测试：用 stub platform-adapter 跑真实 wt-adopt-pr，断言不再出现 "not an integration lane"。
