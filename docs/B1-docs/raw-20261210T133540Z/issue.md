---
schema_version: '1'
local_id: raw-20261210T133540Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261210T133540Z-A
platform_ids:
  gitee:
    issue_id: IL1Z9I
    url: https://gitee.com/zhaoquan/freely/issues/IL1Z9I
    synced_at: ''
  github:
    issue_id: '5345'
    url: https://github.com/chatterzhao/freely/issues/5345
    synced_at: ''
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-10T13:35:40Z'
updated_at: '2026-12-10T21:36:45+08:00'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: open
promoted_children: []
source_candidate: ''
completed_at: '2026-12-10T13:40:00Z'
closeout_note: ''
severity: P1
---

# fix: 已合并工位的 worktree issue.md platform_state 停留在 open，wt-close 收口被误拦

## 现象
两个已 absorbed、平台 issue 已 closed 的 raw（20261209T060938Z / 20261209T080531Z），合并后执行 `freely wt-close --raw-key <key>` 被拦：
`wt-close: platform_state 未同步，请走正规化流程 / issue.md 缺少 platform_state: closed`。
scan 同时把它们标为 `2b_worktree_not_cleaned` 收口项，工位长期残留。

## 证据
- develop 上 `docs/B1-docs/raw-20261209T060938Z/issue.md:26` = `platform_state: closed`
- 对应 dev/test 工位同一文件的 line 26 = `platform_state: open`（工位 HEAD 停在 merge 前的 3d0e4f6b6）
- `docs/system/workspace/scripts/worktree/wt-close:665` 用 `$ISSUES_DIR/$issue_id/issue.md` 取 issue_file；:1090-1135 的 gate 用 `_fm_get` 读工位副本，读到 open 即进入 WTPLATFORM_MISSING 分支。
- `freely wt-close --raw-key 20261209T060938Z --dry-run` 同样在该 gate 停下；两工位 `fleet-status` 均为 CLEAN、无未提交改动。

## 根因
`pr-merge-guarded` 只在 develop 侧写入 `platform_state: closed`（issue-sync before merge commit），没有把该 frontmatter 变更同步回仍然存在的 dev/test 工位。注释（wt-close:1090）声明“pr-merge-guarded writes platform_state: closed to the worktree before merge”，adopt/absorb 合并路径没有兑现这一约定，导致工位本地缓存永远停在 open。

## 影响
正常“合并完成 → wt-close 收口”路径对已合并工位失效。gate 给出的正规化指引要求重新走 feedback → wt-create → B1 → B2 → dev → test → PR → merge，纯清理场景成本过高，诱导用户用 `--skip-platform --reason` 或 `--force` 绕过门禁。

## 期望
- wt-close 遇到工位本地 `platform_state=open` 时，先用已有 `_local_id_open_replicas` 对账平台真相：若平台 raw 确已全部 closed，则视为已同步并继续收口，不要求新建 workflow。
- 或由封装命令提供一步同步（如 `freely issue-sync batch <raw_key>` 自动回写工位 frontmatter），使 `wt-close` 的正常路径可用。
- 平台确实仍有 OPEN 副本时保持现有 fail-closed 行为不变。

## 复现
1. 合并一个 absorb/adopt fix 分支到 develop（issue-sync 把 platform_state 写为 closed，工位副本未同步）
2. `freely wt-close --raw-key <key>` → 报 platform_state 未同步
3. 当前实例：20261209T060938Z、20261209T080531Z 两个工位均复现

> **Freely 治理**：这是 raw issue `raw-20261210T133540Z`。实现前请用 `wt-create --raw-key 20261210T133540Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
