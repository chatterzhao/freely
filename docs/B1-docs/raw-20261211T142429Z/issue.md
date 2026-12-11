---
schema_version: '1'
local_id: raw-20261211T142429Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261211T142429Z-A
platform_ids:
  gitee:
    issue_id: IL28N9
    url: https://gitee.com/zhaoquan/freely/issues/IL28N9
    synced_at: ''
  github:
    issue_id: '5460'
    url: https://github.com/chatterzhao/freely/issues/5460
    synced_at: '2026-12-11T15:23:17Z'
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-11T14:24:29Z'
updated_at: '2026-12-11T15:30:23Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children: []
source_candidate: docs/B1-docs/raw-20261211T142429Z/candidates.md#C-20261211T142429Z-A
completed_at: '2026-12-11T15:30:00Z'
closeout_note: ''
severity: P2
---

# fix: harness_config 第二套模型未读 handshake_supported

## 根因
raw-20261211T100443Z 修复让权威 CLI freely harness-status（harness_status.py）读取 acp.handshake_supported，对 opencode/hwdevspace 降级 satisfied=false（dogfood 实测验证）。但第二套能力模型 harness_config._capabilities()（供 harness_select validate 使用）仍只按 launch_kinds 声明判定，未读 handshake_supported，对 hwdevspace 仍报 session_new/resume/tools/skills 全部 satisfied。

## 影响
构成项目禁止的「第二套语义」分叉：两模型对同一 slot 给出相反可用性结论，harness_select validate 可能通过而 harness-status 判定不可用，导致误委派。证据：test-hwdevspace-acp-adapter.py AT-002/AT-003 仍断言 satisfied；dogfood-freely agent-table 三角色 slot=hwdevspace-apikey-hwdevspace，修复后 harness-status --json satisfied=false 而 harness_config._capabilities 仍返回 True。

## 修复方案
harness_config 与 harness_status 共用同一能力判据（handshake_supported=false → session_new/resume/fork = unsupported），并同步更新 test-hwdevspace-acp-adapter.py 的旧断言。

> **Freely 治理**：这是 raw issue `raw-20261211T142429Z`。实现前请用 `wt-create --raw-key 20261211T142429Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
