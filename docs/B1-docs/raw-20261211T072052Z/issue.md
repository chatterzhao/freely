---
schema_version: '1'
local_id: raw-20261211T072052Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261211T072052Z-A
platform_ids:
  gitee:
    issue_id: IL24UO
    url: https://gitee.com/zhaoquan/freely/issues/IL24UO
    synced_at: ''
  github:
    issue_id: '5386'
    url: https://github.com/chatterzhao/freely/issues/5386
    synced_at: ''
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-11T07:20:52Z'
updated_at: '2026-12-11T15:21:55+08:00'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: open
promoted_children:
- I-20261211T072052Z-A
source_candidate: ''
completed_at: '2026-12-11T07:30:00Z'
closeout_note: ''
severity: P1
---

# fix: packaging aborts on commands.md allowlist gap

## 现象\n\nraw-20261211T055438Z 的 pr-merge-guarded 在 develop 推送与 PR 关闭成功后，安装态刷新失败：\n\n[runtime-file-parity] runtime-referenced file missing from package allowlist: docs/system/workspace/commands.md\n[runtime-file-parity] 1 undeclared runtime file(s) - packaging aborted\n[ERROR] packaging aborted: runtime file / allowlist parity check failed\n\n## 影响\n\n每次合并成功后 nightly 包无法生成/激活；消息降级为 warning 后无人跟进，用户拿到过期 packaged install。\n\n## 期望\n\n1. 将 docs/system/workspace/commands.md 加入 docs/system/workspace/package-allowlist.txt，或修正 runtime-file-parity 的引用解析。\n2. 安装态刷新失败不应只打 warning：要么 fail-closed 阻止收口，要么留下可追踪 debt。\n\n## 证据\n\npr-merge-guarded 输出 2026-12-11T07:16Z，develop head bc4631760（raw-20261211T055438Z 合并）。

> **Freely 治理**：这是 raw issue `raw-20261211T072052Z`。实现前请用 `wt-create --raw-key 20261211T072052Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
