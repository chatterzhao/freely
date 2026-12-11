---
schema_version: '1'
local_id: raw-20261211T100443Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261211T100443Z-A
platform_ids:
  gitee:
    issue_id: IL27HJ
    url: https://gitee.com/zhaoquan/freely/issues/IL27HJ
    synced_at: ''
  github:
    issue_id: '5454'
    url: https://github.com/chatterzhao/freely/issues/5454
    synced_at: '2026-12-11T14:17:10Z'
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-11T10:04:43Z'
updated_at: '2026-12-11T15:15:27Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children: []
source_candidate: docs/B1-docs/raw-20261211T100443Z/candidates.md#C-20261211T100443Z-A
completed_at: '2026-12-11T14:31:00Z'
closeout_note: ''
severity: P1
---

# fix: acp-bridge start hangs with opencode/hwcloud ACP binaries

## 现象\n\n在 dogfood-freely 按 agent-table 配置 manager/worker/reviewer 三个 slot（hwdevspace-apikey-hwdevspace）后，harness-status 显示三角色 satisfied=true；但 acp-bridge.py start 挂起不返回：\n\n- 默认（claude-agent-acp 不存在）：[ERROR] ACP binary not found: claude-agent-acp（快速失败，符合预期）\n- --acp-bin opencode --acp-args 'acp'：进程挂起 >3 分钟，opencode acp 子进程存活，无 socket 就绪日志\n- --acp-bin hwcloud --acp-args 'serve --acp'：同样挂起 >3 分钟\n\n同时 SDK 缺失时会打印 acp_impl=legacy / fallback_to=legacy（自动切换逻辑本身生效）。\n\n## 影响\n\npr-review-guarded 因此报 “ACP bridge 不可用 — owner lane: no delegated worker session”，退回人工审查；Manager/Worker/Reviewer 之间的委派交接无法走通，agent 不能自主主动开发。\n\n## 期望\n\n1. acp-bridge start 对 ACP 握手设置硬超时（如 15s），超时后 fail-closed 并返回可诊断错误，不留下孤儿进程。\n2. 支持 opencode acp 与 hwcloud serve --acp 的实际握手（或在 harness-status 中明确标注为 unsupported 而不是 satisfied）。\n3. 不可用时自动切换回人工/owner lane 的路径要留下可观测的交接记录（谁接手、为何切换）。\n\n## 证据\n\ndogfood-freely/.freely/agent-table.toml；acp-bridge.py start 两次挂起（被手动 kill）；harness-status --json 三角色 satisfied=true。

> **Freely 治理**：这是 raw issue `raw-20261211T100443Z`。实现前请用 `wt-create --raw-key 20261211T100443Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
