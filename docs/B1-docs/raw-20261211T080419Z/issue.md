---
schema_version: '1'
local_id: raw-20261211T080419Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261211T080419Z-A
platform_ids:
  gitee:
    issue_id: IL25R2
    url: https://gitee.com/zhaoquan/freely/issues/IL25R2
    synced_at: ''
  github:
    issue_id: '5418'
    url: https://github.com/chatterzhao/freely/issues/5418
    synced_at: '2026-12-11T08:08:44Z'
primary_platform: gitee
canonical_issue_path: docs/B2-docs/platform/platform-roles/raw-20261211T080419Z/issues/I-20261211T080419Z-A.md
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-11T08:04:19Z'
updated_at: '2026-12-11T08:18:57Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261211T080419Z-A
source_candidate: docs/B1-docs/raw-20261211T080419Z/candidates.md#C-20261211T080419Z-A
completed_at: '2026-12-11T08:12:00Z'
closeout_note: ''
severity: P1
---

# fix: feedback 把平台角色正确的 skipped 当作创建失败

## 现象
配置 primary=gitee/intake=github 后，freely feedback 只在 gitee 创建 raw issue，github 按角色返回 {"status":"skipped","reason":"intake issue entry only"}（正确行为）。但 cmd_feedback 的汇总逻辑把非 created 状态一律计入 _err_count，打印 ERROR 并以 rc=3 退出。
## 影响
自治 agent 无法用退出码判断 feedback 是否成功；角色模式配置下每次反馈都假失败。
## 期望
status=skipped 视为成功（角色模式下的预期结果），不计入 _err_count；仅 status=error 才失败。补单测覆盖 primary+intake 配置下 feedback rc=0。

> **Freely 治理**：这是 raw issue `raw-20261211T080419Z`。实现前请用 `wt-create --raw-key 20261211T080419Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
