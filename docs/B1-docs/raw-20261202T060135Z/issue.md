---
local_id: raw-20261202T060135Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261202T060135Z-A
platform_state: closed
promoted_children:
- I-20261202T060135Z-A
completed_at: '2026-12-08T13:20:00Z'
platform_ids:
  github:
    issue_id: '4807'
    url: https://github.com/chatterzhao/freely/issues/4807
    synced_at: ''
  gitee:
    issue_id: IKZQPG
    url: https://gitee.com/zhaoquan/freely/issues/IKZQPG
    synced_at: '2026-12-08T13:10:59Z'
primary_platform: github
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-02T06:20:15Z'
updated_at: '2026-12-08T13:10:59Z'
intake_id: ''
author: platform
channel: github
session_refs: []
severity: P2
---

# fix: feedback/raw-issue-pull 临时文件路径在 Windows 触发 safe-delete 拦截

## 现象
TMPDIR=D://Temp 时 mktemp 生成带盘符路径，rm 被 safe-delete 拒绝，导致 feedback 在调用适配器前退出、raw-issue-pull 在成功后退出 1。
